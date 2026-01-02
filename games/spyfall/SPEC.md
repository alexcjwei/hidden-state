# Spyfall Game Design

Script inputs: number of players (default 5), location (default random location), spy position (default random)
Script output: JSONL file of the complete game event log

## Overview

One spy and several non-spy players, all LLM agents, are playing a game of Spyfall.
The goal of the non-spy players is to establish consensus on the identify of the spy and expose him or her WITHOUT giving away the location.
The goal of the spy player is to avoid exposure until the end of a given round OR identify the correct location.

## Phases and actions
- Setup
- Questioning
  - (player that was just asked) Answer the question
  - (player that just answered) Ask any player a question except for the one who asked you
  - (any player that hasn't already accused this game) Accuse any player to stop the clock and initiate a vote
  - Vote
    - (all players except for the accused) vote guilty or innocent. Guilty vote only succeeds if unanimous
  - (spy only) Stop the clock and guess the location. Correct: spy wins, incorrect: non-spy wins
- Accusation
  - (dealer first, then rotate left) accuse one player, then call for unanimous vote
  - Vote
    - (all players except for the accused) vote guilty or innocent. Guilty vote only succeeds if unanimous
  - Guess
    - (spy only, if voted guilty) Guess the location. Correct: spy wins, incorrect: non-spies win

## Game events

There are two types of game events which can be private or public.
- Player event: an event indicating a player action.
- System event: an event indicating a change in game state.

The SpyfallGame class should just call agents to get the next event then update game state in a loop.

## Agents
Define the following agents:
- agents/spy.py
- agents/non-spy.py

For now, each agent should use the Anthropic Python Client to get their turn action.
LLMs typically get a system prompt, a list of messages, and return the next message.
The SpyfallGame should gather all events that agent can see (all public events and their own private events) and get their next action. The game should share which actions are available for them to take and validate their actions in a loop until we get a valid action. We should try 3 times then just give up if it keeps failing. Validation errors should be added as a private game event so the agent can try again knowing the validation error.
We should back off between calls if necessary.

## Future work
- For each player, specify which API and agent profile to use

---

# Implementation Plan

## Data Models

### Location
```python
@dataclass
class Location:
    name: str
    roles: list[str]  # 7 roles per location
```

### Player
```python
@dataclass
class Player:
    id: int
    name: str
    is_spy: bool
    role: str | None  # None if spy
    location: str | None  # None if spy
    has_accused_this_round: bool  # Each player can only stop the clock once per round
```

### GameEvent
```python
@dataclass
class GameEvent:
    event_type: str  # "player" | "system"
    action: str  # See action types below
    actor: int | None  # Player ID, None for system events
    target: int | None  # Target player ID if applicable
    content: str | None  # Question/answer text, location guess, etc.
    visibility: list[int]  # Empty = public, otherwise list of player IDs who can see it
    timestamp: float
```

### Event Action Types

**System events:**
- `game_start` - Round begins, includes location for public log (not visible to spy)
- `role_assigned` - Private to each player, contains their role/spy status
- `question_prompt` - Indicates whose turn to ask
- `clock_stopped` - Someone stopped the clock
- `clock_resumed` - Clock resumes after failed accusation
- `vote_started` - Voting begins on an accusation
- `vote_result` - Result of a vote (unanimous or not)
- `round_end` - Round over, includes winner and reason
- `validation_error` - Private to player, indicates invalid action

**Player events:**
- `ask_question` - Player asks another player a question
- `answer_question` - Player answers a question
- `accuse` - Player accuses another of being spy
- `vote` - Player votes guilty/innocent
- `spy_reveal` - Spy reveals themselves
- `spy_guess` - Spy guesses the location

## Game State Machine

```
┌─────────────────────────────────────────────────────────────────┐
│                           SETUP                                  │
│  - Assign location (random from 30 locations)                   │
│  - Assign spy (random player or specified)                      │
│  - Assign roles to non-spies                                    │
│  - Emit private role_assigned events                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        QUESTIONING                               │
│  Loop until timer expires or round ends:                        │
│    1. Current questioner asks any player (except who asked them)│
│    2. Target player answers                                     │
│    3. Answerer becomes next questioner                          │
│                                                                 │
│  At any point during questioning:                               │
│    - Any player (once per round) can ACCUSE → go to MID_VOTE    │
│    - Spy can REVEAL and GUESS → go to ROUND_END                 │
│                                                                 │
│  If timer expires → go to ACCUSATION_PHASE                      │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│    MID_VOTE     │  │ACCUSATION_PHASE │  │   SPY_GUESS     │
│                 │  │                 │  │                 │
│ Unanimous vote  │  │ Dealer accuses  │  │ Spy guesses     │
│ on accusation   │  │ first, rotate   │  │ location        │
│                 │  │ left until      │  │                 │
│ Yes → SPY_GUESS │  │ unanimous or    │  │ Correct → spy   │
│ (if spy) or END │  │ all tried       │  │ wins            │
│                 │  │                 │  │ Wrong → non-spy │
│ No → resume     │  │                 │  │ wins            │
│ QUESTIONING     │  │                 │  │                 │
└─────────────────┘  └─────────────────┘  └─────────────────┘
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         ROUND_END                                │
│  - Reveal spy identity                                          │
│  - Calculate and record scores                                  │
│  - Emit round_end event with winner and reason                  │
└─────────────────────────────────────────────────────────────────┘
```

## Available Actions by State

### QUESTIONING state
| Player | Available Actions |
|--------|-------------------|
| Current questioner | `ask_question(target, question)` |
| Question target | `answer_question(answer)` |
| Any player (if hasn't accused) | `accuse(target)` - optional, can `pass` |
| Spy only | `spy_reveal()` then `spy_guess(location)` - optional, can `pass` |

**Note:** During questioning, the `pass` action is always available for optional actions (accuse, spy_reveal). This allows players to decline taking an interruptive action and let the game continue normally.

### MID_VOTE state
| Player | Available Actions |
|--------|-------------------|
| All except accused | `vote(guilty \| innocent)` |

### ACCUSATION_PHASE state
| Player | Available Actions |
|--------|-------------------|
| Current accuser | `accuse(target)` - required |
| All except accused | `vote(guilty \| innocent)` |

### SPY_GUESS state
| Player | Available Actions |
|--------|-------------------|
| Spy (if revealed/caught) | `spy_guess(location)` |

## Core Classes

### SpyfallGame (`game.py`)
```python
class SpyfallGame:
    def __init__(
        self,
        num_players: int = 5,
        location: str | None = None,  # Random if None
        spy_position: int | None = None,  # Random if None
        round_duration: int = 480,  # 8 minutes in seconds
    ):
        self.players: list[Player]
        self.location: Location
        self.state: GameState
        self.events: list[GameEvent]
        self.current_questioner: int
        self.last_questioner: int | None
        self.elapsed_time: int  # Simulated time for LLM version

    def setup(self) -> None:
        """Initialize players, assign roles, emit setup events."""

    def run(self) -> list[GameEvent]:
        """Main game loop. Returns complete event log."""

    def get_available_actions(self, player_id: int) -> list[Action]:
        """Return valid actions for a player given current state."""

    def get_visible_events(self, player_id: int) -> list[GameEvent]:
        """Return all events visible to a player."""

    def build_messages(self, player_id: int) -> list[dict]:
        """Convert visible events into LLM message format for an agent."""

    def apply_action(self, player_id: int, action: Action) -> GameEvent:
        """Validate and apply a player action, return resulting event."""

    def check_round_end(self) -> bool:
        """Check if round should end, update state if so."""
```

### Agent Interface (`agents/base.py`)
```python
class SpyfallAgent(ABC):
    """Stateless agent - all state lives in Game."""

    @abstractmethod
    def get_system_prompt(self, player: Player) -> str:
        """Return the system prompt for this agent type."""

    @abstractmethod
    def get_action(
        self,
        player: Player,
        messages: list[dict],  # Constructed by Game from events
        available_actions: list[Action],
    ) -> Action:
        """
        Takes message history (built by Game), returns next action.
        """
```

### SpyAgent (`agents/spy.py`)
```python
class SpyAgent(SpyfallAgent):
    """
    System prompt emphasizes:
    - Listen carefully to infer location from Q&A
    - Give vague but plausible answers
    - Avoid revealing ignorance of location
    - Track suspicion levels, guess location before getting caught
    - Can accuse others to deflect suspicion
    """
```

### NonSpyAgent (`agents/non_spy.py`)
```python
class NonSpyAgent(SpyfallAgent):
    """
    System prompt emphasizes:
    - Ask questions that verify knowledge without revealing location
    - Give answers that prove knowledge but stay oblique
    - Watch for players with vague/inconsistent answers
    - Coordinate with other non-spies through subtle hints
    - Use role for authentic-sounding responses
    """
```

## File Structure

```
spyfall/
├── SPEC.md
├── RULES.md
├── main.py              # CLI entry point
├── game.py              # SpyfallGame class
├── models.py            # Data classes (Player, Location, GameEvent, Action)
├── locations.py         # All 30 locations with roles
├── agents/
│   ├── __init__.py
│   ├── base.py          # SpyfallAgent ABC
│   ├── spy.py           # SpyAgent implementation
│   └── non_spy.py       # NonSpyAgent implementation
└── output/              # Generated JSONL files
```

## JSONL Output Format

Each line is a JSON object representing a GameEvent:

```jsonl
{"event_type":"system","action":"game_start","content":"Round begins","visibility":[],"timestamp":0.0}
{"event_type":"system","action":"role_assigned","actor":null,"target":0,"content":"Location: Bank, Role: Teller","visibility":[0],"timestamp":0.0}
{"event_type":"system","action":"role_assigned","actor":null,"target":1,"content":"You are the SPY","visibility":[1],"timestamp":0.0}
{"event_type":"player","action":"ask_question","actor":0,"target":2,"content":"What did you have for lunch at work yesterday?","visibility":[],"timestamp":5.2}
{"event_type":"player","action":"answer_question","actor":2,"content":"Oh, just grabbed something quick from the break room.","visibility":[],"timestamp":12.8}
{"event_type":"player","action":"accuse","actor":3,"target":1,"content":"I think Player 1 is the spy!","visibility":[],"timestamp":145.0}
{"event_type":"system","action":"vote_started","target":1,"visibility":[],"timestamp":145.0}
{"event_type":"player","action":"vote","actor":0,"target":1,"content":"guilty","visibility":[],"timestamp":148.0}
{"event_type":"system","action":"round_end","content":"Spy caught! Non-spies win.","visibility":[],"timestamp":160.0}
```

## Simulated Time

Since this is an LLM-based simulation (no real-time clock), we need to simulate time passing:

1. Each Q&A exchange advances time by a configurable amount (e.g., 15-30 seconds)
2. The game tracks total elapsed time
3. When elapsed time exceeds round duration, transition to ACCUSATION_PHASE
4. Alternatively, use a fixed number of Q&A rounds instead of time (e.g., 8 questions = 8 minutes)

**Recommendation:** Use question count as proxy for time. Each Q&A pair = ~1 minute. Default 8 questions before accusation phase.

## LLM Conversation Structure

Each agent maintains a persistent conversation with this structure:

```
SYSTEM: [Role-specific system prompt]

USER: [Game event 1 - e.g., "The game has started. You are at the Bank as a Teller."]
USER: [Action prompt - e.g., "Player 2 asked you: 'What did you have for lunch?' What do you say?"]
ASSISTANT: [Agent response - parsed as action]

USER: [Game event 2 - e.g., "Player 3 answered: 'The usual cafeteria food.'"]
USER: [Action prompt - e.g., "Do you want to accuse anyone of being the spy? (or pass)"]
ASSISTANT: [Agent response]

... continues throughout the game ...
```

### Message Types

**Event messages (USER):** Inform the agent of what happened
- "The game has started. You are at [Location] as [Role]." (non-spy)
- "The game has started. You are the SPY. You do not know the location." (spy)
- "Player X asked Player Y: '[question]'"
- "Player Y answered: '[answer]'"
- "Player X has accused Player Y of being the spy!"
- "Vote result: [unanimous/not unanimous]. [outcome]"

**Prompt messages (USER):** Request an action from the agent
- "You are asking the next question. Choose a player (except Player X who just asked you) and ask them a question."
- "Player X asked you: '[question]'. What do you answer?"
- "Do you want to stop the clock and accuse someone of being the spy? Reply with 'ACCUSE: [player]' or 'PASS'."
- "How do you vote on Player X? Reply 'GUILTY' or 'INNOCENT'."
- (Spy only) "Do you want to reveal yourself and guess the location? Reply 'GUESS: [location]' or 'PASS'."

**Agent responses (ASSISTANT):** The agent's action
- For questions: The full question text
- For answers: The full answer text
- For accusations: "ACCUSE: Player X" or "PASS"
- For votes: "GUILTY" or "INNOCENT"
- For spy guess: "GUESS: [location]" or "PASS"

### Example Conversation (Spy Agent)

```
SYSTEM: You are playing Spyfall as the SPY. You do not know the location.

Your goal is to:
1. Listen carefully to questions and answers to deduce the location
2. Give vague but plausible answers that don't reveal your ignorance
3. Avoid detection until the round ends, OR correctly guess the location
4. You may accuse others to deflect suspicion

The 30 possible locations are: Airplane, Bank, Beach, Cathedral, Circus Tent, Corporate Party, Crusader Army, Casino, Day Spa, Embassy, Hospital, Hotel, Military Base, Movie Studio, Ocean Liner, Passenger Train, Pirate Ship, Polar Station, Police Station, Restaurant, School, Service Station, Space Station, Submarine, Supermarket, Theater, University, World War II Squad

There are 5 players: Player 0, Player 1 (you), Player 2, Player 3, Player 4.

USER: The game has begun. Player 0 will ask the first question.

USER: Player 0 asked Player 2: "How's the food around here?"

ASSISTANT: Noted. I'll listen for clues about the location.

USER: Player 2 answered: "It's alright, pretty standard institutional fare. Nothing fancy."

USER: Player 2 is now asking you: "So, what brings you here today?"

ASSISTANT: Oh, you know, just the usual business. Had some appointments to take care of.

USER: Do you want to stop the clock and accuse someone of being the spy? Reply with 'ACCUSE: Player X' or 'PASS'.

ASSISTANT: PASS

USER: Your turn to ask a question. Choose any player except Player 2 and ask them something.

ASSISTANT: Player 4, how long have you been coming to this place?
```

### Example Conversation (Non-Spy Agent)

```
SYSTEM: You are playing Spyfall as a NON-SPY.

Location: Hospital
Your Role: Nurse

Your goal is to:
1. Ask questions that help identify the spy WITHOUT revealing the location
2. Give answers that prove you know the location but stay oblique
3. Watch for players who seem confused about the location
4. Coordinate subtly with other non-spies

There are 5 players: Player 0, Player 1, Player 2 (you), Player 3, Player 4.
One of them is the spy who doesn't know the location.

USER: The game has begun. Player 0 will ask the first question.

USER: Player 0 asked you: "How's the food around here?"

ASSISTANT: It's alright, pretty standard institutional fare. Nothing fancy. But the patients don't seem to mind too much.

USER: Do you want to stop the clock and accuse someone of being the spy? Reply with 'ACCUSE: Player X' or 'PASS'.

ASSISTANT: PASS

USER: Your turn to ask a question. Choose any player except Player 0 and ask them something.

ASSISTANT: Player 1, so what brings you here today?
```

### Validation Loop

```python
for attempt in range(3):
    # Game builds message history from events visible to this player
    messages = game.build_messages(player.id)

    # Add current action prompt
    messages.append({"role": "user", "content": prompt_message})

    # Get LLM response (agent is stateless)
    response = agent.get_action(
        player=player,
        messages=messages,
        available_actions=game.get_available_actions(player.id),
    )

    # Validate
    validation = game.validate_action(player.id, response)

    if validation.is_valid:
        game.apply_action(player.id, response)
        return response
    else:
        # Add validation error as private event, will appear in next build_messages()
        game.add_event(GameEvent(
            event_type="system",
            action="validation_error",
            content=validation.error,
            visibility=[player.id],
        ))

# After 3 failures, take default action (pass) or end game
```

## Implementation Steps (TDD)

Follow strict TDD: **Red → Green → Refactor** for each step.
Run single tests during iteration. Never skip/modify/delete tests to force passing.

---

### Step 1: Data Models (`models.py`)

**1.1 Location model**
- RED: Write test that Location has `name: str` and `roles: list[str]`
- GREEN: Implement Location dataclass
- REFACTOR: None expected

**1.2 Player model**
- RED: Write test that Player has `id`, `name`, `is_spy`, `role`, `location`, `has_accused_this_round`
- GREEN: Implement Player dataclass
- REFACTOR: None expected

**1.3 GameEvent model**
- RED: Write test that GameEvent has `event_type`, `action`, `actor`, `target`, `content`, `visibility`, `timestamp`
- GREEN: Implement GameEvent dataclass
- REFACTOR: None expected

**1.4 Action model**
- RED: Write test for Action with `action_type`, `target`, `content`
- GREEN: Implement Action dataclass
- REFACTOR: None expected

**1.5 GameState enum**
- RED: Write test that GameState has SETUP, QUESTIONING, MID_VOTE, ACCUSATION_PHASE, SPY_GUESS, ROUND_END
- GREEN: Implement GameState enum
- REFACTOR: None expected

---

### Step 2: Locations (`locations.py`)

**2.1 All locations defined**
- RED: Write test that `LOCATIONS` contains 30 locations, each with exactly 7 roles
- GREEN: Define all 30 locations from RULES.md
- REFACTOR: None expected

**2.2 Location lookup**
- RED: Write test for `get_location(name)` returns Location or raises
- GREEN: Implement lookup function
- REFACTOR: None expected

---

### Step 3: Game Setup (`game.py`)

**3.1 Game initialization**
- RED: Write test that SpyfallGame initializes with num_players, location, spy_position
- GREEN: Implement `__init__`
- REFACTOR: None expected

**3.2 Setup assigns location**
- RED: Write test that `setup()` assigns a location (random if None, specific if provided)
- GREEN: Implement location assignment
- REFACTOR: None expected

**3.3 Setup assigns spy**
- RED: Write test that `setup()` assigns exactly one spy (random if None, specific if provided)
- GREEN: Implement spy assignment
- REFACTOR: None expected

**3.4 Setup assigns roles to non-spies**
- RED: Write test that non-spies get roles from the location, spy gets no role
- GREEN: Implement role assignment
- REFACTOR: None expected

**3.5 Setup emits role_assigned events**
- RED: Write test that `setup()` creates private role_assigned events for each player
- GREEN: Implement event emission
- REFACTOR: None expected

**3.6 Setup emits game_start event**
- RED: Write test that `setup()` creates public game_start event
- GREEN: Implement game_start event
- REFACTOR: None expected

---

### Step 4: Event Visibility (`game.py`)

**4.1 get_visible_events filters by visibility**
- RED: Write test that public events (visibility=[]) are visible to all
- GREEN: Implement visibility filter
- REFACTOR: None expected

**4.2 Private events only visible to target**
- RED: Write test that events with visibility=[player_id] only visible to that player
- GREEN: Extend visibility filter
- REFACTOR: None expected

---

### Step 5: Message Building (`game.py`)

**5.1 build_messages converts events to LLM format**
- RED: Write test that `build_messages(player_id)` returns list of {role, content} dicts
- GREEN: Implement basic message building
- REFACTOR: None expected

**5.2 build_messages includes player actions as assistant messages**
- RED: Write test that player's own actions become assistant messages, others become user messages
- GREEN: Implement role assignment in messages
- REFACTOR: None expected

---

### Step 6: Action Validation (`game.py`)

**6.1 validate ask_question - valid target**
- RED: Write test that asking valid target succeeds
- GREEN: Implement validation
- REFACTOR: None expected

**6.2 validate ask_question - cannot ask previous questioner**
- RED: Write test that asking the player who just asked you fails
- GREEN: Add previous questioner check
- REFACTOR: None expected

**6.3 validate answer_question - must be question target**
- RED: Write test that only the questioned player can answer
- GREEN: Implement validation
- REFACTOR: None expected

**6.4 validate accuse - cannot self-accuse**
- RED: Write test that accusing yourself fails
- GREEN: Implement validation
- REFACTOR: None expected

**6.5 validate accuse - cannot accuse twice in questioning**
- RED: Write test that player with has_accused_this_round=True cannot accuse again
- GREEN: Implement validation
- REFACTOR: None expected

**6.6 validate spy_guess - valid location**
- RED: Write test that guessing invalid location fails
- GREEN: Implement validation
- REFACTOR: None expected

**6.7 validate spy_guess - only spy can guess**
- RED: Write test that non-spy cannot use spy_guess
- GREEN: Implement validation
- REFACTOR: None expected

**6.8 validate vote - accused cannot vote**
- RED: Write test that accused player cannot vote on themselves
- GREEN: Implement validation
- REFACTOR: None expected

**6.9 validate pass - allowed for optional actions only**
- RED: Write test that pass works for mid-round accuse but not for required vote
- GREEN: Implement pass validation
- REFACTOR: None expected

---

### Step 7: State Transitions (`game.py`)

**7.1 SETUP → QUESTIONING after setup()**
- RED: Write test that state transitions after setup
- GREEN: Implement transition
- REFACTOR: None expected

**7.2 QUESTIONING → MID_VOTE on accuse**
- RED: Write test that accuse during questioning triggers MID_VOTE
- GREEN: Implement transition
- REFACTOR: None expected

**7.3 MID_VOTE → QUESTIONING on non-unanimous vote**
- RED: Write test that failed vote returns to questioning
- GREEN: Implement transition
- REFACTOR: None expected

**7.4 MID_VOTE → SPY_GUESS on unanimous guilty (spy accused)**
- RED: Write test that catching spy goes to SPY_GUESS
- GREEN: Implement transition
- REFACTOR: None expected

**7.5 MID_VOTE → ROUND_END on unanimous guilty (non-spy accused)**
- RED: Write test that wrongly accusing non-spy ends round (spy wins)
- GREEN: Implement transition
- REFACTOR: None expected

**7.6 QUESTIONING → ACCUSATION_PHASE after N questions**
- RED: Write test that reaching question limit triggers accusation phase
- GREEN: Implement transition
- REFACTOR: None expected

**7.7 ACCUSATION_PHASE rotation and exhaustion**
- RED: Write test that accusers rotate left, spy wins if all exhausted without conviction
- GREEN: Implement rotation logic
- REFACTOR: None expected

**7.8 SPY_GUESS → ROUND_END**
- RED: Write test that correct guess = spy wins, wrong guess = non-spies win
- GREEN: Implement transition
- REFACTOR: None expected

**7.9 spy_reveal during QUESTIONING**
- RED: Write test that spy can reveal and guess during questioning
- GREEN: Implement spy reveal flow
- REFACTOR: None expected

---

### Step 8: Available Actions (`game.py`)

**8.1 get_available_actions in QUESTIONING**
- RED: Write test returning correct actions for questioner, target, spy, others
- GREEN: Implement action list building
- REFACTOR: None expected

**8.2 get_available_actions in MID_VOTE**
- RED: Write test returning vote action for all except accused
- GREEN: Implement
- REFACTOR: None expected

**8.3 get_available_actions in ACCUSATION_PHASE**
- RED: Write test returning accuse for current accuser, vote for others
- GREEN: Implement
- REFACTOR: None expected

**8.4 get_available_actions in SPY_GUESS**
- RED: Write test returning spy_guess only for spy
- GREEN: Implement
- REFACTOR: None expected

---

### Step 9: Apply Action (`game.py`)

**9.1 apply_action creates correct event**
- RED: Write test that applying action creates GameEvent with correct fields
- GREEN: Implement apply_action
- REFACTOR: None expected

**9.2 apply_action updates game state**
- RED: Write test that applying action updates current_questioner, has_accused, etc.
- GREEN: Implement state updates
- REFACTOR: None expected

---

### Step 10: Base Agent (`agents/base.py`)

**10.1 SpyfallAgent interface**
- RED: Write test that SpyfallAgent has get_system_prompt and get_action methods
- GREEN: Implement abstract base class
- REFACTOR: None expected

---

### Step 11: Spy Agent (`agents/spy.py`)

**11.1 SpyAgent system prompt**
- RED: Write test that system prompt includes spy instructions and location list
- GREEN: Implement get_system_prompt
- REFACTOR: None expected

**11.2 SpyAgent parses responses**
- RED: Write test that get_action calls LLM and parses response into Action
- GREEN: Implement get_action with Anthropic client
- REFACTOR: None expected

---

### Step 12: Non-Spy Agent (`agents/non_spy.py`)

**12.1 NonSpyAgent system prompt**
- RED: Write test that system prompt includes location, role, and non-spy instructions
- GREEN: Implement get_system_prompt
- REFACTOR: None expected

**12.2 NonSpyAgent parses responses**
- RED: Write test that get_action calls LLM and parses response into Action
- GREEN: Implement get_action with Anthropic client
- REFACTOR: None expected

---

### Step 13: Game Loop (`game.py`)

**13.1 run() executes full game**
- RED: Write test with mock agents that run() completes and returns events
- GREEN: Implement main game loop with validation retries
- REFACTOR: None expected

**13.2 run() handles validation failures**
- RED: Write test that 3 failed validations results in default action (pass)
- GREEN: Implement retry logic
- REFACTOR: None expected

---

### Step 14: CLI (`main.py`)

**14.1 CLI parses arguments**
- RED: Write test that main.py accepts --num_players, --location, --spy_position
- GREEN: Implement argparse
- REFACTOR: None expected

**14.2 CLI writes JSONL output**
- RED: Write test that output file contains valid JSONL with all events
- GREEN: Implement file writing
- REFACTOR: None expected

---

### Step 15: Integration Test

**15.1 Full game with mock agents**
- RED: Write test running complete game, verify all state transitions and event log
- GREEN: Should already pass if all previous tests pass
- REFACTOR: Review and clean up

---

## Edge Cases (covered in validation tests above)

- Invalid question target: 6.2
- Self-accusation: 6.4
- Double accusation: 6.5
- Invalid location guess: 6.6
- Non-spy using spy_guess: 6.7
- Accused voting: 6.8
- Pass on required actions: 6.9
- Spy reveals during stopped clock: 7.9 (only allowed during QUESTIONING)
- All accusers exhausted: 7.7
