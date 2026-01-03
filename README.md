# Hidden State

Research project exploring LLM performance in deception and social deduction games.

## Quick Start

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure API key
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# Run Spyfall game
python -m games.spyfall.main --num-players 5 --model claude-sonnet-4-5-20250929
```

## Project Structure

```
hidden-state/
├── CLAUDE.md              # Development guidelines (see this first!)
├── games/
│   └── spyfall/          # Spyfall social deduction game
│       ├── README.md     # Game-specific docs
│       ├── game.py       # Core game engine
│       ├── models.py     # Data models (Location, Player, GameState, etc.)
│       ├── locations.py  # 28 locations with 7 roles each
│       ├── agents/       # LLM agents (spy.py, non_spy.py)
│       └── tests/        # 18 comprehensive test files
└── requirements.txt      # Python dependencies
```

## Current Games

- **Spyfall**: Social deduction game where one spy tries to identify a secret location while non-spies try to identify the spy. See @games/spyfall/README.md

## Development

See @CLAUDE.md for development guidelines, testing approach, and coding standards.
