"""Tests for CLI (Step 14)."""

import json
import os
import sys
import tempfile
from unittest.mock import Mock, patch

import pytest

from models import Action, GameEvent


class TestCLIArgumentParsing:
    """14.1 CLI parses arguments."""

    def test_cli_accepts_num_players(self):
        """CLI should accept --num_players argument."""
        from main import parse_args

        args = parse_args(["--num_players", "7"])
        assert args.num_players == 7

    def test_cli_default_num_players(self):
        """CLI should default to 5 players."""
        from main import parse_args

        args = parse_args([])
        assert args.num_players == 5

    def test_cli_accepts_location(self):
        """CLI should accept --location argument."""
        from main import parse_args

        args = parse_args(["--location", "Bank"])
        assert args.location == "Bank"

    def test_cli_default_location_is_none(self):
        """CLI should default location to None (random)."""
        from main import parse_args

        args = parse_args([])
        assert args.location is None

    def test_cli_accepts_spy_position(self):
        """CLI should accept --spy_position argument."""
        from main import parse_args

        args = parse_args(["--spy_position", "2"])
        assert args.spy_position == 2

    def test_cli_default_spy_position_is_none(self):
        """CLI should default spy_position to None (random)."""
        from main import parse_args

        args = parse_args([])
        assert args.spy_position is None

    def test_cli_accepts_output(self):
        """CLI should accept --output argument for output file."""
        from main import parse_args

        args = parse_args(["--output", "game.jsonl"])
        assert args.output == "game.jsonl"

    def test_cli_default_output(self):
        """CLI should have a default output filename."""
        from main import parse_args

        args = parse_args([])
        assert args.output is not None
        assert args.output.endswith(".jsonl")


class TestCLIJSONLOutput:
    """14.2 CLI writes JSONL output."""

    def test_cli_writes_jsonl_file(self):
        """CLI should write events to JSONL file."""
        from main import run_game

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            # Create mock agents
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = agent_action
            non_spy_agent.get_action.side_effect = agent_action

            run_game(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_path=output_path,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            # File should exist
            assert os.path.exists(output_path)

            # Read and verify contents
            with open(output_path, "r") as f:
                lines = f.readlines()

            assert len(lines) > 0
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_cli_jsonl_valid_json_lines(self):
        """Each line in JSONL output should be valid JSON."""
        from main import run_game

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = agent_action
            non_spy_agent.get_action.side_effect = agent_action

            run_game(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_path=output_path,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            with open(output_path, "r") as f:
                lines = f.readlines()

            for line in lines:
                # Each line should be valid JSON
                event = json.loads(line)
                assert isinstance(event, dict)
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_cli_jsonl_contains_event_fields(self):
        """JSONL output should contain required GameEvent fields."""
        from main import run_game

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = agent_action
            non_spy_agent.get_action.side_effect = agent_action

            run_game(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_path=output_path,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            with open(output_path, "r") as f:
                lines = f.readlines()

            for line in lines:
                event = json.loads(line)
                # Required fields from GameEvent
                assert "event_type" in event
                assert "action" in event
                assert "visibility" in event
                assert "timestamp" in event
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_cli_jsonl_contains_game_start(self):
        """JSONL output should contain game_start event."""
        from main import run_game

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = agent_action
            non_spy_agent.get_action.side_effect = agent_action

            run_game(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_path=output_path,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            with open(output_path, "r") as f:
                lines = f.readlines()

            events = [json.loads(line) for line in lines]
            actions = [e["action"] for e in events]

            assert "game_start" in actions
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_cli_jsonl_contains_round_end(self):
        """JSONL output should contain round_end event."""
        from main import run_game

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = agent_action
            non_spy_agent.get_action.side_effect = agent_action

            run_game(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_path=output_path,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            with open(output_path, "r") as f:
                lines = f.readlines()

            events = [json.loads(line) for line in lines]
            actions = [e["action"] for e in events]

            assert "round_end" in actions
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)


class TestStreamingOutput:
    """Test real-time streaming of events to JSONL file."""

    def test_game_accepts_output_file(self):
        """SpyfallGame should accept an output_file parameter."""
        from game import SpyfallGame

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            game = SpyfallGame(num_players=3, location="Bank", spy_position=0, output_file=output_path)
            assert game.output_file == output_path
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_setup_writes_events_immediately(self):
        """Setup events should be written to file immediately."""
        from game import SpyfallGame

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            game = SpyfallGame(num_players=3, location="Bank", spy_position=0, output_file=output_path)
            game.setup()

            # File should have events immediately after setup
            with open(output_path, "r") as f:
                lines = f.readlines()

            # Should have role_assigned events and game_start
            assert len(lines) >= 4  # 3 role_assigned + 1 game_start
            events = [json.loads(line) for line in lines]
            actions = [e["action"] for e in events]
            assert "role_assigned" in actions
            assert "game_start" in actions
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_events_written_as_game_progresses(self):
        """Events should be written incrementally during game."""
        from game import SpyfallGame

        with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
            output_path = f.name

        try:
            game = SpyfallGame(num_players=3, location="Bank", spy_position=0, output_file=output_path)

            spy_agent = Mock()
            non_spy_agent = Mock()

            lines_after_setup = []
            lines_during_game = []

            def spy_action(player, messages, available_actions, context=None):
                # Check file contents during game
                with open(output_path, "r") as f:
                    lines_during_game.append(len(f.readlines()))

                if "spy_reveal" in available_actions:
                    return Action(action_type="spy_reveal")
                if "spy_guess" in available_actions:
                    return Action(action_type="spy_guess", content="Bank")
                return Action(action_type="pass")

            def non_spy_action(player, messages, available_actions, context=None):
                if "ask_question" in available_actions:
                    target = 0 if player.id != 0 else 1
                    return Action(action_type="ask_question", target=target, content="Question?")
                if "answer_question" in available_actions:
                    return Action(action_type="answer_question", content="Answer.")
                return Action(action_type="pass")

            spy_agent.get_action.side_effect = spy_action
            non_spy_agent.get_action.side_effect = non_spy_action

            game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

            # Lines should have increased during game
            with open(output_path, "r") as f:
                final_lines = len(f.readlines())

            # Should have more events at end than during the game's first check
            if lines_during_game:
                assert final_lines > lines_during_game[0]
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
