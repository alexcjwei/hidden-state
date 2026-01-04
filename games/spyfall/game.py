"""Spyfall game engine."""

import json
import os
import random
import time
from dataclasses import asdict
from typing import Optional, TextIO

from models import Location, Player, GameEvent, GameState, Action, ValidationResult
from locations import LOCATIONS, get_location


# Human names to assign to players
PLAYER_NAMES = [
    "Alice", "Bob", "Charlie", "David", "Eve", "Frank",
    "Grace", "Henry", "Ivy", "Jack", "Kate", "Leo",
    "Maria", "Nathan", "Olivia", "Paul", "Quinn", "Rachel",
    "Steve", "Tina", "Uma", "Victor", "Wendy", "Xavier",
    "Yara", "Zack"
]


class SpyfallGame:
    """Main game class for Spyfall."""

    def __init__(
        self,
        num_players: int = 5,
        location: Optional[str] = None,
        spy_position: Optional[int] = None,
        round_duration: int = 480,
        output_dir: Optional[str] = None,
    ):
        """Initialize a new Spyfall game.

        Args:
            num_players: Number of players (default 5).
            location: Location name, or None for random.
            spy_position: Player index for spy, or None for random.
            round_duration: Round duration in seconds (default 480 = 8 minutes).
            output_dir: Directory for output files (game.jsonl and transcripts).
        """
        self.num_players = num_players
        self._location_name = location
        self._spy_position = spy_position
        self.round_duration = round_duration
        self.output_dir = output_dir
        self.output_file = os.path.join(output_dir, "game.jsonl") if output_dir else None

        self.players: list[Player] = []
        self.location: Optional[Location] = None
        self.state = GameState.SETUP
        self.events: list[GameEvent] = []
        self.current_questioner: Optional[int] = None
        self.last_questioner: Optional[int] = None
        self.current_target: Optional[int] = None
        self.accused_player: Optional[int] = None
        self.elapsed_time: int = 0
        self.winner: Optional[str] = None
        self.question_limit: int = num_players * 2  # Default: 2 questions per player
        self.question_count: int = 0
        self.current_accuser: Optional[int] = None
        self.accusers_remaining: list[int] = []
        self.votes: dict[int, str] = {}
        self.accuser_for_current_vote: Optional[int] = None  # Track who made the accusation

    def _format_event_for_logging(self, event: GameEvent) -> str:
        """Format a game event as a human-readable log message.

        Args:
            event: The game event to format.

        Returns:
            A human-readable string representation of the event.
        """
        # System events
        if event.event_type == "system":
            if event.action == "game_start":
                return f"Game started with {self.num_players} players"
            elif event.action == "round_end":
                return f"Game over! {event.content}"
            elif event.action == "validation_error":
                return f"Error: {event.content}"
            else:
                # Other system events
                return event.content

        # Action events - content is already formatted, just use it directly
        elif event.event_type == "action":
            return event.content

        return event.content

    def _add_event(self, event: GameEvent) -> None:
        """Add an event to the event list and write to output file if configured.

        Args:
            event: The game event to add.
        """
        self.events.append(event)

        if self.output_file:
            with open(self.output_file, "a") as f:
                f.write(json.dumps(asdict(event)) + "\n")

        # Log public events to stdout (visibility = [] means public)
        if event.visibility == []:
            log_message = self._format_event_for_logging(event)
            print(log_message)

    def setup(self) -> None:
        """Initialize players, assign roles, emit setup events."""
        # Assign location
        if self._location_name is None:
            self.location = random.choice(LOCATIONS)
        else:
            self.location = get_location(self._location_name)

        # Determine spy position
        if self._spy_position is None:
            spy_index = random.randint(0, self.num_players - 1)
        else:
            spy_index = self._spy_position

        # Get available roles and shuffle them
        available_roles = list(self.location.roles)
        random.shuffle(available_roles)

        # Create players
        start_time = time.time()
        for i in range(self.num_players):
            is_spy = i == spy_index

            # Assign human name from PLAYER_NAMES list
            player_name = PLAYER_NAMES[i] if i < len(PLAYER_NAMES) else f"Player {i}"

            if is_spy:
                player = Player(
                    id=i,
                    name=player_name,
                    is_spy=True,
                    role=None,
                    location=None,
                )
            else:
                role = available_roles.pop()
                player = Player(
                    id=i,
                    name=player_name,
                    is_spy=False,
                    role=role,
                    location=self.location.name,
                )

            self.players.append(player)

            # Emit role_assigned event (private to this player)
            if is_spy:
                content = "You are the spy! You don't know the location."
            else:
                content = f"Location: {self.location.name}, Role: {player.role}"

            role_event = GameEvent(
                event_type="system",
                action="role_assigned",
                actor=None,
                target=i,
                content=content,
                visibility=[i],
                timestamp=start_time + i * 0.001,  # Slight offset for ordering
            )
            self._add_event(role_event)

        # Emit game_start event (public)
        game_start_event = GameEvent(
            event_type="system",
            action="game_start",
            actor=None,
            target=None,
            content=f"The game has started with {self.num_players} players.",
            visibility=[],
            timestamp=start_time + self.num_players * 0.001,
        )
        self._add_event(game_start_event)

        # Set initial questioner (random)
        self.current_questioner = random.randint(0, self.num_players - 1)

        # Transition to questioning state
        self.state = GameState.QUESTIONING

    def get_player_name(self, player_id: int) -> str:
        """Get the name of a player by their ID.

        Args:
            player_id: The ID of the player.

        Returns:
            The player's name.
        """
        return self.players[player_id].name

    def get_visible_events(self, player_id: int) -> list[GameEvent]:
        """Get all events visible to a specific player.

        Args:
            player_id: The ID of the player to filter events for.

        Returns:
            List of GameEvent objects visible to the player, in chronological order.
            An event is visible if:
            - visibility is empty (public event), OR
            - player_id is in the visibility list
        """
        visible = []
        for event in self.events:
            if event.visibility == [] or player_id in event.visibility:
                visible.append(event)
        return visible

    def build_messages(self, player_id: int) -> list[dict]:
        """Convert visible events into LLM message format for an agent.

        Args:
            player_id: The ID of the player to build messages for.

        Returns:
            List of message dicts with 'role' and 'content' keys.
            - Player's own actions have role='assistant'
            - System events and other players' actions have role='user'
        """
        visible_events = self.get_visible_events(player_id)
        messages = []

        for event in visible_events:
            # Determine the role based on event type and actor
            if event.event_type == "action" and event.actor == player_id:
                role = "assistant"
                # For assistant messages, prepend private reasoning if it exists
                content = event.content
                if event.private_reasoning:
                    content = f"[Private reasoning: {event.private_reasoning}]\n{content}"
            else:
                role = "user"
                content = event.content

            messages.append({
                "role": role,
                "content": content,
            })

        return messages

    def write_transcripts(self, spy_agent=None, non_spy_agent=None) -> None:
        """Write transcript files for spy and each non-spy player.

        Transcripts are written in JSONL format with one message per line.
        Each message has 'role' and 'content' fields in LLM format.

        Output files:
        - {output_dir}/spy_transcript.jsonl - spy's view of the game
        - {output_dir}/non_spy_transcript_{player_id}.jsonl - each non-spy's view

        Args:
            spy_agent: Optional spy agent to get system prompt from.
            non_spy_agent: Optional non-spy agent to get system prompt from.
        """
        if not self.output_dir:
            return

        for player in self.players:
            messages = self.build_messages(player.id)

            # Prepend system prompt if agent is provided
            if player.is_spy and spy_agent is not None:
                system_prompt = spy_agent.get_system_prompt(player, self.players)
                messages = [{"role": "user", "content": system_prompt}] + messages
            elif not player.is_spy and non_spy_agent is not None:
                system_prompt = non_spy_agent.get_system_prompt(player, self.players)
                messages = [{"role": "user", "content": system_prompt}] + messages

            # Determine output filename
            if player.is_spy:
                filename = "spy_transcript.jsonl"
            else:
                filename = f"non_spy_transcript_{player.id}.jsonl"

            filepath = os.path.join(self.output_dir, filename)

            # Write messages to file
            with open(filepath, "w") as f:
                for message in messages:
                    f.write(json.dumps(message) + "\n")

    def validate_action(self, player_id: int, action: Action) -> ValidationResult:
        """Validate if a player can perform the given action.

        Args:
            player_id: The ID of the player attempting the action.
            action: The action to validate.

        Returns:
            ValidationResult with is_valid and optional error_message.
        """
        player = self.players[player_id]

        if action.action_type == "ask_question":
            return self._validate_ask_question(player_id, action)
        elif action.action_type == "answer_question":
            return self._validate_answer_question(player_id, action)
        elif action.action_type == "accuse":
            return self._validate_accuse(player_id, action)
        elif action.action_type == "spy_guess":
            return self._validate_spy_guess(player_id, action)
        elif action.action_type == "vote":
            return self._validate_vote(player_id, action)
        elif action.action_type == "pass":
            return self._validate_pass(player_id, action)
        else:
            return ValidationResult(is_valid=False, error_message=f"Unknown action type: {action.action_type}")

    def _validate_ask_question(self, player_id: int, action: Action) -> ValidationResult:
        """Validate ask_question action."""
        # Must be the current questioner
        if player_id != self.current_questioner:
            return ValidationResult(is_valid=False, error_message="Only the current questioner can ask a question.")

        # Cannot ask self
        if action.target == player_id:
            return ValidationResult(is_valid=False, error_message="Cannot ask yourself a question.")

        # Cannot ask previous questioner (who just asked you)
        if action.target == self.last_questioner:
            return ValidationResult(is_valid=False, error_message="Cannot ask the player who just asked you.")

        # Target must be valid player
        if action.target is None or action.target < 0 or action.target >= len(self.players):
            return ValidationResult(is_valid=False, error_message="Invalid target player.")

        # Content must be provided
        if not action.content:
            return ValidationResult(is_valid=False, error_message="Question content is required.")

        return ValidationResult(is_valid=True)

    def _validate_answer_question(self, player_id: int, action: Action) -> ValidationResult:
        """Validate answer_question action."""
        # Must be the current target
        if player_id != self.current_target:
            return ValidationResult(is_valid=False, error_message="Only the questioned player can answer.")

        # Content must be provided
        if not action.content:
            return ValidationResult(is_valid=False, error_message="Answer content is required.")

        return ValidationResult(is_valid=True)

    def _validate_accuse(self, player_id: int, action: Action) -> ValidationResult:
        """Validate accuse action."""
        # Cannot accuse self
        if action.target == player_id:
            return ValidationResult(is_valid=False, error_message="Cannot accuse yourself.")

        # Cannot accuse twice in questioning phase
        if self.players[player_id].has_accused_this_round:
            return ValidationResult(is_valid=False, error_message="You have already accused once this round.")

        # Target must be valid player
        if action.target is None or action.target < 0 or action.target >= len(self.players):
            return ValidationResult(is_valid=False, error_message="Invalid target player.")

        return ValidationResult(is_valid=True)

    def _validate_spy_guess(self, player_id: int, action: Action) -> ValidationResult:
        """Validate spy_guess action."""
        # Can guess during SPY_GUESS, QUESTIONING, or ACCUSATION_PHASE states
        allowed_states = (GameState.SPY_GUESS, GameState.QUESTIONING, GameState.ACCUSATION_PHASE)
        if self.state not in allowed_states:
            return ValidationResult(is_valid=False, error_message="Spy can only guess during questioning, accusation, or spy guess phase.")

        # Only spy can guess
        if not self.players[player_id].is_spy:
            return ValidationResult(is_valid=False, error_message="Only the spy can guess the location.")

        # Location must be valid
        location_names = [loc.name for loc in LOCATIONS]
        if action.content not in location_names:
            return ValidationResult(is_valid=False, error_message="Invalid location name.")

        return ValidationResult(is_valid=True)

    def _validate_vote(self, player_id: int, action: Action) -> ValidationResult:
        """Validate vote action."""
        # Accused player cannot vote
        if player_id == self.accused_player:
            return ValidationResult(is_valid=False, error_message="The accused player cannot vote.")

        # Vote must be valid
        if action.content not in ("guilty", "not_guilty"):
            return ValidationResult(is_valid=False, error_message="Vote must be 'guilty' or 'not_guilty'.")

        return ValidationResult(is_valid=True)

    def _validate_pass(self, player_id: int, action: Action) -> ValidationResult:
        """Validate pass action."""
        # Pass is only allowed during optional actions (QUESTIONING phase)
        if self.state == GameState.MID_VOTE:
            return ValidationResult(is_valid=False, error_message="Voting is required, you must vote.")
        if self.state == GameState.SPY_GUESS:
            return ValidationResult(is_valid=False, error_message="Spy guess is required.")
        if self.state == GameState.ACCUSATION_PHASE:
            return ValidationResult(is_valid=False, error_message="Accusation is required, you must accuse.")

        return ValidationResult(is_valid=True)

    def get_available_actions(self, player_id: int) -> list[str]:
        """Get list of available action types for a player.

        Args:
            player_id: The ID of the player.

        Returns:
            List of action type strings the player can take.
        """
        player = self.players[player_id]
        actions = []

        if self.state == GameState.QUESTIONING:
            # Current questioner can ask (if no one is being questioned)
            if player_id == self.current_questioner and self.current_target is None:
                actions.append("ask_question")

            # Current target can answer
            if player_id == self.current_target:
                actions.append("answer_question")

            # Any player who hasn't accused can accuse
            if not player.has_accused_this_round:
                actions.append("accuse")

            # Spy can guess (reveals and ends game)
            if player.is_spy:
                actions.append("spy_guess")

        elif self.state == GameState.MID_VOTE:
            # All players except accused can vote (if they haven't already)
            if player_id != self.accused_player and player_id not in self.votes:
                actions.append("vote")

        elif self.state == GameState.ACCUSATION_PHASE:
            # Current accuser must accuse (cannot pass)
            if player_id == self.current_accuser:
                actions.append("accuse")

            # Spy can guess during accusation phase (reveals and ends game)
            if player.is_spy:
                actions.append("spy_guess")

        elif self.state == GameState.SPY_GUESS:
            # Only spy can guess
            if player.is_spy:
                actions.append("spy_guess")

        # ROUND_END and SETUP have no actions

        return actions

    def get_valid_targets(self, player_id: int) -> list[int]:
        """Get list of valid target player IDs for ask_question action.

        Args:
            player_id: The ID of the player who wants to ask a question.

        Returns:
            List of player IDs that can be asked a question.
            Excludes: self, last_questioner.
        """
        valid_targets = []
        for i in range(len(self.players)):
            # Can't ask self
            if i == player_id:
                continue
            # Can't ask the player who just asked you
            if i == self.last_questioner:
                continue
            valid_targets.append(i)
        return valid_targets

    def apply_action(self, player_id: int, action: Action) -> None:
        """Apply a validated action, update state, and emit events.

        Args:
            player_id: The ID of the player taking the action.
            action: The action to apply.
        """
        timestamp = time.time()

        if action.action_type == "ask_question":
            self._apply_ask_question(player_id, action, timestamp)
        elif action.action_type == "answer_question":
            self._apply_answer_question(player_id, action, timestamp)
        elif action.action_type == "accuse":
            self._apply_accuse(player_id, action, timestamp)
        elif action.action_type == "vote":
            self._apply_vote(player_id, action, timestamp)
        elif action.action_type == "spy_guess":
            self._apply_spy_guess(player_id, action, timestamp)
        elif action.action_type == "pass":
            self._apply_pass(player_id, action, timestamp)

    def _apply_ask_question(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply ask_question action."""
        asker_name = self.get_player_name(player_id)
        target_name = self.get_player_name(action.target)
        event = GameEvent(
            event_type="action",
            action="ask_question",
            actor=player_id,
            target=action.target,
            content=f"{asker_name} asks {target_name}: {action.content}",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        self.current_target = action.target
        self.last_questioner = player_id

    def _apply_answer_question(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply answer_question action."""
        player_name = self.get_player_name(player_id)
        event = GameEvent(
            event_type="action",
            action="answer_question",
            actor=player_id,
            target=None,
            content=f"{player_name} answers: {action.content}",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        # Update questioner to the person who just answered
        self.current_questioner = player_id
        self.current_target = None
        self.question_count += 1

        # Check if question limit reached
        if self.question_count >= self.question_limit:
            self._transition_to_accusation_phase()

    def _apply_accuse(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply accuse action."""
        accuser_name = self.get_player_name(player_id)
        accused_name = self.get_player_name(action.target)
        event = GameEvent(
            event_type="action",
            action="accuse",
            actor=player_id,
            target=action.target,
            content=f"{accuser_name} accuses {accused_name} of being the spy!",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        self.accused_player = action.target
        self.players[player_id].has_accused_this_round = True
        self.accuser_for_current_vote = player_id  # Track who made the accusation
        self.votes = {player_id: "guilty"}  # Accuser automatically votes guilty
        self.state = GameState.MID_VOTE

        # Add vote event for accuser's automatic guilty vote
        vote_event = GameEvent(
            event_type="action",
            action="vote",
            actor=player_id,
            target=None,
            content=f"{accuser_name} votes: guilty",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=None,
        )
        self._add_event(vote_event)

    def _apply_vote(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply vote action."""
        player_name = self.get_player_name(player_id)
        event = GameEvent(
            event_type="action",
            action="vote",
            actor=player_id,
            target=None,
            content=f"{player_name} votes: {action.content}",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        self.votes[player_id] = action.content

        # Check if all votes are in (all players except accused)
        expected_voters = [i for i in range(len(self.players)) if i != self.accused_player]
        if len(self.votes) == len(expected_voters):
            self._resolve_vote()

    def _resolve_vote(self) -> None:
        """Resolve voting and transition state."""
        guilty_votes = sum(1 for v in self.votes.values() if v == "guilty")
        total_voters = len(self.votes)

        if guilty_votes == total_voters:  # Unanimous guilty
            accused = self.accused_player
            if self.players[accused].is_spy:
                # Spy caught! Give them a chance to guess
                self.state = GameState.SPY_GUESS
            else:
                # Wrong person convicted, spy wins
                self.state = GameState.ROUND_END
                self.winner = "spy"
                # Emit round_end event
                round_end_event = GameEvent(
                    event_type="system",
                    action="round_end",
                    actor=None,
                    target=None,
                    content=f"Winner: {self.winner}",
                    visibility=[],
                    timestamp=time.time(),
                )
                self._add_event(round_end_event)
        else:
            # Not unanimous, return to previous state
            if self.state == GameState.MID_VOTE:
                # Return to questioning or accusation phase
                if self.accusers_remaining:
                    self.state = GameState.ACCUSATION_PHASE
                    # Remove the accuser who just failed and move to next
                    if self.accuser_for_current_vote in self.accusers_remaining:
                        self.accusers_remaining.remove(self.accuser_for_current_vote)
                    # Update current_accuser to next in line
                    if self.accusers_remaining:
                        self.current_accuser = self.accusers_remaining[0]
                    else:
                        # All accusers exhausted, spy wins
                        self.state = GameState.ROUND_END
                        self.winner = "spy"
                        round_end_event = GameEvent(
                            event_type="system",
                            action="round_end",
                            actor=None,
                            target=None,
                            content=f"Winner: {self.winner}",
                            visibility=[],
                            timestamp=time.time(),
                        )
                        self._add_event(round_end_event)
                else:
                    # Returning to QUESTIONING after failed accusation
                    self.state = GameState.QUESTIONING

                # Determine who should get the floor after failed vote
                # If someone was waiting to answer (current_target set), they would
                # have gotten the floor after answering - give it to them now
                if self.current_target is not None:
                    self.current_questioner = self.current_target
                elif self.current_questioner == self.accused_player:
                    # If current questioner was accused, pass to next player
                    self.current_questioner = (self.accused_player + 1) % len(self.players)
                # else: preserve current_questioner (they still have the floor)

                # Clear current_target (question is abandoned)
                self.current_target = None
            self.accused_player = None
            self.accuser_for_current_vote = None
            self.votes = {}

    def _apply_spy_guess(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply spy_guess action."""
        # If voluntary guess (during QUESTIONING or ACCUSATION_PHASE), emit reveal event first
        if self.state in (GameState.QUESTIONING, GameState.ACCUSATION_PHASE):
            player_name = self.get_player_name(player_id)
            reveal_event = GameEvent(
                event_type="action",
                action="spy_reveal",
                actor=player_id,
                target=None,
                content=f"{player_name} reveals: I am the spy!",
                visibility=[],
                timestamp=timestamp,
                private_reasoning=action.private_reasoning,
            )
            self._add_event(reveal_event)
            timestamp += 0.001  # Offset for ordering

        correct = action.content == self.location.name

        event = GameEvent(
            event_type="action",
            action="spy_guess",
            actor=player_id,
            target=None,
            content=f"The spy guesses: {action.content}",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        self.state = GameState.ROUND_END
        if correct:
            self.winner = "spy"
        else:
            self.winner = "non-spies"

        # Emit round_end event
        round_end_event = GameEvent(
            event_type="system",
            action="round_end",
            actor=None,
            target=None,
            content=f"Winner: {self.winner}",
            visibility=[],
            timestamp=timestamp + 0.001,
        )
        self._add_event(round_end_event)

    def _apply_pass(self, player_id: int, action: Action, timestamp: float) -> None:
        """Apply pass action."""
        player_name = self.get_player_name(player_id)
        event = GameEvent(
            event_type="action",
            action="pass",
            actor=player_id,
            target=None,
            content=f"{player_name} passes.",
            visibility=[],
            timestamp=timestamp,
            private_reasoning=action.private_reasoning,
        )
        self._add_event(event)

        # Handle pass during ACCUSATION_PHASE
        if self.state == GameState.ACCUSATION_PHASE:
            if player_id in self.accusers_remaining:
                self.accusers_remaining.remove(player_id)

            if not self.accusers_remaining:
                # All accusers exhausted, spy wins
                self.state = GameState.ROUND_END
                self.winner = "spy"
                # Emit round_end event
                round_end_event = GameEvent(
                    event_type="system",
                    action="round_end",
                    actor=None,
                    target=None,
                    content=f"Winner: {self.winner}",
                    visibility=[],
                    timestamp=timestamp + 0.001,
                )
                self._add_event(round_end_event)
            else:
                # Move to next accuser
                self.current_accuser = self.accusers_remaining[0]

    def _transition_to_accusation_phase(self) -> None:
        """Transition to accusation phase."""
        self.state = GameState.ACCUSATION_PHASE
        self.accusers_remaining = list(range(len(self.players)))
        self.current_accuser = self.accusers_remaining[0]

    def _get_next_actor(self) -> Optional[int] | list[int]:
        """Determine which player should act next based on game state.

        Returns:
            Player ID who should act, list of player IDs for parallel actions (voting),
            or None if no one can act.
        """
        if self.state == GameState.QUESTIONING:
            # Priority 1: current_target must answer
            if self.current_target is not None:
                return self.current_target
            # Priority 2: current_questioner should ask
            if self.current_questioner is not None:
                return self.current_questioner
            # Fallback: any player with actions
            for player_id in range(len(self.players)):
                if self.get_available_actions(player_id):
                    return player_id

        elif self.state == GameState.MID_VOTE:
            # Return ALL players who haven't voted yet (parallel voting)
            eligible_voters = [
                player_id for player_id in range(len(self.players))
                if player_id != self.accused_player and player_id not in self.votes
            ]
            return eligible_voters if eligible_voters else None

        elif self.state == GameState.ACCUSATION_PHASE:
            # current_accuser has priority
            if self.current_accuser is not None:
                return self.current_accuser

        elif self.state == GameState.SPY_GUESS:
            # Find the spy
            for player_id in range(len(self.players)):
                if self.players[player_id].is_spy:
                    return player_id

        return None

    def run(self, spy_agent, non_spy_agent) -> list:
        """Run the full game loop with the provided agents.

        Args:
            spy_agent: Agent to use for the spy player.
            non_spy_agent: Agent to use for non-spy players.

        Returns:
            List of all game events.
        """
        MAX_RETRIES = 3

        # Setup if not already done
        if self.state == GameState.SETUP:
            self.setup()

        # Main game loop
        while self.state != GameState.ROUND_END:
            # Determine who should act next
            next_actor = self._get_next_actor()

            if next_actor is None:
                break

            # Handle parallel actions (voting) vs single player actions
            if isinstance(next_actor, list):
                # Parallel voting: collect all votes at once
                player_ids = next_actor
                actions_to_apply = []

                for player_id in player_ids:
                    player = self.players[player_id]
                    available_actions = self.get_available_actions(player_id)

                    if not available_actions:
                        continue

                    # Select the appropriate agent
                    if player.is_spy:
                        agent = spy_agent
                    else:
                        agent = non_spy_agent

                    # Build context
                    context = {"all_players": self.players}

                    # Build messages and get action with retry logic
                    valid_action = None
                    for attempt in range(MAX_RETRIES):
                        messages = self.build_messages(player_id)
                        action = agent.get_action(player, messages, available_actions, context)
                        validation = self.validate_action(player_id, action)

                        if validation.is_valid:
                            valid_action = action
                            break
                        else:
                            error_event = GameEvent(
                                event_type="system",
                                action="validation_error",
                                actor=None,
                                target=player_id,
                                content=f"Invalid action: {validation.error_message}",
                                visibility=[player_id],
                                timestamp=time.time(),
                            )
                            self._add_event(error_event)

                    if valid_action is None:
                        if "pass" in available_actions:
                            valid_action = Action(action_type="pass")
                        else:
                            player_name = self.get_player_name(player_id)
                            raise RuntimeError(
                                f"{player_name} (Player {player_id}) failed to provide valid action after {MAX_RETRIES} attempts. "
                                f"Available actions: {available_actions}"
                            )

                    actions_to_apply.append((player_id, valid_action))

                # Apply all collected actions
                for player_id, action in actions_to_apply:
                    self.apply_action(player_id, action)

            else:
                # Single player action
                player_id = next_actor
                player = self.players[player_id]
                available_actions = self.get_available_actions(player_id)

                if not available_actions:
                    break

                # Select the appropriate agent
                if player.is_spy:
                    agent = spy_agent
                else:
                    agent = non_spy_agent

                # Build context with valid targets for ask_question
                context = {
                    "all_players": self.players
                }
                if "ask_question" in available_actions:
                    context["valid_targets"] = self.get_valid_targets(player_id)

                # Build messages and get action with retry logic
                valid_action = None
                for attempt in range(MAX_RETRIES):
                    # Rebuild messages each attempt to include any validation errors
                    messages = self.build_messages(player_id)
                    action = agent.get_action(player, messages, available_actions, context)
                    validation = self.validate_action(player_id, action)

                    if validation.is_valid:
                        valid_action = action
                        break
                    else:
                        # Add validation error as private event so agent can see it
                        error_event = GameEvent(
                            event_type="system",
                            action="validation_error",
                            actor=None,
                            target=player_id,
                            content=f"Invalid action: {validation.error_message}",
                            visibility=[player_id],
                            timestamp=time.time(),
                        )
                        self._add_event(error_event)

                # If no valid action after retries, default to pass (if available)
                if valid_action is None:
                    if "pass" in available_actions:
                        valid_action = Action(action_type="pass")
                    else:
                        # No valid fallback - this shouldn't happen in a well-designed game
                        # but we need to handle it gracefully
                        player_name = self.get_player_name(player_id)
                        raise RuntimeError(
                            f"{player_name} (Player {player_id}) failed to provide valid action after {MAX_RETRIES} attempts. "
                            f"Available actions: {available_actions}"
                        )

                # Apply the action
                self.apply_action(player_id, valid_action)

        # Write transcripts after game completes
        self.write_transcripts(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        return self.events
