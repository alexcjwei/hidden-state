"""CLI entry point for Spyfall game simulation."""

import argparse
from typing import Optional

from game import SpyfallGame
from agents.spy import SpyAgent
from agents.non_spy import NonSpyAgent


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command line arguments.

    Args:
        args: Command line arguments (uses sys.argv if None).

    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        description="Run a Spyfall game simulation with LLM agents."
    )

    parser.add_argument(
        "--num-players",
        type=int,
        default=5,
        help="Number of players in the game (default: 5)",
    )

    parser.add_argument(
        "--location",
        type=str,
        default=None,
        help="Location for the game (default: random)",
    )

    parser.add_argument(
        "--spy-position",
        type=int,
        default=None,
        help="Player position of the spy (0-indexed, default: random)",
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="output/",
        help="Output directory for game files (default: output/)",
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode to see exact LLM input/output messages",
    )

    return parser.parse_args(args)


def run_game(
    num_players: int,
    location: Optional[str],
    spy_position: Optional[int],
    output_dir: str,
    spy_agent=None,
    non_spy_agent=None,
    debug: bool = False,
) -> None:
    """Run a complete Spyfall game and write events to JSONL.

    Args:
        num_players: Number of players in the game.
        location: Location name (None for random).
        spy_position: Spy player index (None for random).
        output_dir: Directory for output files (game.jsonl and transcripts).
        spy_agent: Optional spy agent (uses SpyAgent if None).
        non_spy_agent: Optional non-spy agent (uses NonSpyAgent if None).
        debug: If True, print LLM input/output messages to stdout.
    """
    import os

    # Create agents if not provided
    if spy_agent is None:
        spy_agent = SpyAgent(debug=debug)
    if non_spy_agent is None:
        non_spy_agent = NonSpyAgent(debug=debug)

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Construct output file path
    output_path = os.path.join(output_dir, "game.jsonl")

    # Clear output file before starting (streaming will append)
    with open(output_path, "w") as f:
        pass

    # Create and run game with streaming output
    game = SpyfallGame(
        num_players=num_players,
        location=location,
        spy_position=spy_position,
        output_dir=output_dir,
    )

    game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)


def main() -> None:
    """Main entry point."""
    args = parse_args()

    run_game(
        num_players=args.num_players,
        location=args.location,
        spy_position=args.spy_position,
        output_dir=args.output_dir,
        debug=args.debug,
    )


if __name__ == "__main__":
    main()
