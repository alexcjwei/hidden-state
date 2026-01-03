# Development Guidelines

## Methodology
Follow Research → Plan → Implementation.
Follow TDD for Implementation: Red Tests → Green Tests → Refactor.

## Code Style
- Python 3.14+ features preferred
- Use Pydantic for data validation
- Type hints required for all function signatures
- Follow existing patterns in codebase

## Architecture
- **Game Engine**: State machine pattern (@games/spyfall/game.py)
- **Data Models**: Pydantic models (@games/spyfall/models.py)
- **Agents**: Stateless LLM agents with system prompts (@games/spyfall/agents/)
- **Event System**: All game actions emit events logged to JSONL

## Common Commands

```bash
# Run all tests
pytest

# Run specific test file
pytest games/spyfall/tests/test_game_loop.py

# Run single test
pytest games/spyfall/tests/test_game_loop.py::test_questioning_phase_basic_flow -v

# Run game
python -m games.spyfall.main --num-players 5 --model claude-sonnet-4-5-20250929
```

## Testing Requirements
* Write tests based on real input/output, not internal states
* Red → Green → Refactor
* Confirm test fails before implementing
* Never skip/modify/delete tests to force passing
* Prefer running single tests during iteration
* 18 test files cover: models, game logic, agents, integration, CLI

## Key Patterns
- **Validation**: All actions validated before execution, 3 retries with feedback
- **Event Visibility**: Events filtered per player (spy sees less than non-spies)
- **Message Building**: Convert events to LLM conversation format (system/user/assistant roles)
- **State Transitions**: SETUP → QUESTIONING → MID_VOTE/ACCUSATION → SPY_GUESS → ROUND_END

## Environment Setup
Requires `.env` file with:
```
ANTHROPIC_API_KEY=your_key_here
```

## Git Workflow
- Branch: main
- Commit message format: Imperative mood ("Add feature" not "Added feature")

