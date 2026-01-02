"""Tests for event logging to stdout."""

import pytest
from io import StringIO
from unittest.mock import patch

from game import SpyfallGame
from models import GameState, Action


class TestEventLoggingToStdout:
    """Tests for logging game events to stdout."""

    def test_game_start_event_is_logged_to_stdout(self):
        """Game start event should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            game.setup()
            output = fake_stdout.getvalue()

        # Should contain game start information
        assert "Game started" in output or "Starting game" in output

    def test_role_assignment_is_not_logged_to_stdout(self):
        """Role assignments should NOT be logged to stdout (they are private)."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            game.setup()
            output = fake_stdout.getvalue()

        # Should NOT contain private role information in stdout
        # (stdout is public, roles are private to each player)
        assert "Teller" not in output  # Specific role
        assert "Armored Car Driver" not in output  # Specific role

    def test_question_event_is_logged_to_stdout(self):
        """Question events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Player 0 asks Player 1 a question
            action = Action(
                action_type="ask_question",
                target=1,
                content="What do you do here?"
            )
            game.apply_action(0, action)
            output = fake_stdout.getvalue()

        # Should log the question
        assert "Alice" in output  # Player 0 is Alice
        assert "asks" in output.lower() or "question" in output.lower()
        assert "Bob" in output  # Player 1 is Bob
        assert "What do you do here?" in output

    def test_answer_event_is_logged_to_stdout(self):
        """Answer events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # First, ask a question
        game.apply_action(0, Action(
            action_type="ask_question",
            target=1,
            content="What do you do here?"
        ))

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Then answer it
            action = Action(
                action_type="answer_question",
                content="I work with numbers all day."
            )
            game.apply_action(1, action)
            output = fake_stdout.getvalue()

        # Should log the answer
        assert "Bob" in output  # Player 1 is Bob
        assert "answers" in output.lower() or "replied" in output.lower()
        assert "I work with numbers all day." in output

    def test_accusation_event_is_logged_to_stdout(self):
        """Accusation events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Player 1 accuses Player 0
            action = Action(
                action_type="accuse",
                target=0
            )
            game.apply_action(1, action)
            output = fake_stdout.getvalue()

        # Should log the accusation
        assert "Bob" in output  # Player 1 is Bob
        assert "accuses" in output.lower() or "accusation" in output.lower()
        assert "Alice" in output  # Player 0 is Alice
        assert "spy" in output.lower()

    def test_vote_event_is_logged_to_stdout(self):
        """Vote events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Trigger an accusation first to enable voting
        game.apply_action(1, Action(
            action_type="accuse",
            target=0
        ))

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Player 2 votes
            action = Action(
                action_type="vote",
                content="guilty"
            )
            game.apply_action(2, action)
            output = fake_stdout.getvalue()

        # Should log the vote
        assert "Charlie" in output  # Player 2 is Charlie
        assert "votes" in output.lower() or "voted" in output.lower()
        assert "guilty" in output.lower()

    def test_spy_reveal_event_is_logged_to_stdout(self):
        """Spy reveal events should be logged to stdout (via voluntary spy_guess)."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Spy guesses during QUESTIONING (reveals and guesses in one action)
            action = Action(action_type="spy_guess", content="Bank")
            game.apply_action(0, action)
            output = fake_stdout.getvalue()

        # Should log the spy reveal
        assert "Alice" in output  # Player 0 is Alice
        assert "spy" in output.lower()
        assert "reveal" in output.lower()

    def test_spy_guess_event_is_logged_to_stdout(self):
        """Spy guess events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        # Set to SPY_GUESS state (e.g., spy was caught via voting)
        game.state = GameState.SPY_GUESS

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Spy guesses location (no reveal needed, already caught)
            action = Action(
                action_type="spy_guess",
                content="Airport"
            )
            game.apply_action(0, action)
            output = fake_stdout.getvalue()

        # Should log the guess
        assert "spy" in output.lower()
        assert "guess" in output.lower()
        assert "Airport" in output

    def test_round_end_event_is_logged_to_stdout(self):
        """Round end events should be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            # Spy guesses wrong location during QUESTIONING (reveals, guesses, ends game)
            game.apply_action(0, Action(
                action_type="spy_guess",
                content="Airport"  # Wrong, actual is Bank
            ))
            output = fake_stdout.getvalue()

        # Should log the round end
        assert "won" in output.lower() or "wins" in output.lower() or "winner" in output.lower()

    def test_validation_error_is_not_logged_to_stdout(self):
        """Validation errors should NOT be logged to stdout (they are private)."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Manually create a validation error event (private)
        from models import GameEvent
        import time
        error_event = GameEvent(
            event_type="system",
            action="validation_error",
            actor=None,
            target=0,
            content="Invalid action: test error",
            visibility=[0],  # Private to player 0
            timestamp=time.time(),
        )

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            game._add_event(error_event)
            output = fake_stdout.getvalue()

        # Should NOT log private events to stdout
        assert output == ""

    def test_multiple_events_are_all_logged(self):
        """Multiple events should all be logged to stdout."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            game.setup()

            # Ask question
            game.apply_action(0, Action(
                action_type="ask_question",
                target=1,
                content="What do you do?"
            ))

            # Answer question
            game.apply_action(1, Action(
                action_type="answer_question",
                content="I work here."
            ))

            output = fake_stdout.getvalue()

        # Should contain all events
        assert "Game started" in output or "Starting game" in output
        assert "What do you do?" in output
        assert "I work here." in output
        # Count number of events logged (rough check)
        lines = [line for line in output.strip().split('\n') if line.strip()]
        assert len(lines) >= 3  # At least: game start, question, answer

    def test_logging_format_is_human_readable(self):
        """Logged events should be human-readable, not JSON."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)

        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            game.setup()
            output = fake_stdout.getvalue()

        # Should NOT be JSON format
        assert not output.strip().startswith('{')
        assert '"event_type"' not in output
        assert '"action"' not in output

        # Should be human-readable text
        assert len(output) > 0
