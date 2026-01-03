# Spyfall

Social deduction game where one spy tries to identify a secret location while non-spies try to identify the spy.

## Quick Reference

**Run Game:**
```bash
python -m games.spyfall.main --num-players 5 --model claude-sonnet-4-5-20250929
```

**Run Tests:**
```bash
pytest games/spyfall/tests/                                    # All tests
pytest games/spyfall/tests/test_game_loop.py                  # Single file
pytest games/spyfall/tests/test_game_loop.py::test_name -v    # Single test
```

## Game Overview

**Setup:**
- 5-8 players, one random spy
- Spy doesn't know location
- Non-spies know location + their role (e.g., "Pilot" at "Airplane")

**Gameplay:**
1. **Questioning Phase**: Players ask/answer questions to identify the spy without revealing location
2. **Accusation**: Any player can accuse another (unanimous vote required to convict)
3. **Spy Guess**: If spy is convicted, they get one chance to guess the location and still win

**Win Conditions:**
- Non-spies win: Convict spy AND spy fails to guess location
- Spy wins: Correctly guess location OR survive round OR get non-spy convicted

## Key Files

| File | Purpose |
|------|---------|
| `game.py` | Core engine: state machine, validation, event emission |
| `models.py` | Data models: Location, Player, GameState, GameEvent, Action |
| `locations.py` | 28 locations × 7 roles each |
| `main.py` | CLI entry point |
| `agents/base.py` | Abstract SpyfallAgent interface |
| `agents/spy.py` | Spy agent: listen for clues, give vague answers |
| `agents/non_spy.py` | Non-spy agent: identify spy, protect location |

## Game State Machine

```
SETUP
  ↓
QUESTIONING (Q&A exchanges, optional accusations)
  ├→ ACCUSE: MID_VOTE
  ├→ SPY_GUESS: SPY_GUESS → ROUND_END
  └→ TIME_EXPIRED: ACCUSATION_PHASE

MID_VOTE (unanimous vote on accusation)
  ├→ GUILTY (spy): SPY_GUESS → ROUND_END
  ├→ GUILTY (non-spy): ROUND_END (spy wins)
  └→ NOT_UNANIMOUS: back to QUESTIONING or ACCUSATION_PHASE

ACCUSATION_PHASE (post-time-limit accusations rotate)
  ├→ ACCUSATION → MID_VOTE
  ├→ ALL_EXHAUSTED: ROUND_END (spy wins)
  └→ SPY_GUESS: SPY_GUESS → ROUND_END

SPY_GUESS
  ├→ CORRECT: ROUND_END (spy wins)
  └→ WRONG: ROUND_END (non-spies win)
```

## Output Files

After running, check `output/` directory:
- `game.jsonl` - Complete event log
- `spy_transcript.jsonl` - Spy's view (filtered events)
- `non_spy_transcript_X.jsonl` - Each non-spy's view

## Testing Structure

18 test files covering:
- **Models**: Location, Player, GameEvent, Action, GameState
- **Game Logic**: Setup, state transitions, action validation, event visibility
- **Agents**: System prompts, action parsing, retry logic
- **Integration**: Full game scenarios end-to-end
- **CLI**: Argument parsing and execution

## Implementation Details

**Action Validation:**
- All actions validated before execution
- 3 retry attempts with validation error feedback
- Falls back to "pass" action if all retries fail

**Event System:**
- Every game action emits events
- Events have visibility rules (public/private/role-specific)
- Logged to JSONL for analysis

**LLM Integration:**
- Stateless agents (game state lives in SpyfallGame)
- System prompt defines agent behavior
- Events → LLM messages → Action parsing
- Supports Claude 3.5 Sonnet and Claude 4/4.5

## Additional Docs

- Full spec: SPEC.md
- Detailed rules: RULES.md
