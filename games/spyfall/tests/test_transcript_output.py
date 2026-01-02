"""Tests for transcript output functionality."""

import json
import os
import tempfile
from unittest.mock import Mock

import pytest

from models import Action


class TestTranscriptOutputFiles:
    """Test that transcripts are written to correct files."""

    def test_spy_transcript_file_created(self):
        """Spy transcript should be written to {output_dir}/spy_transcript.jsonl."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")
            assert os.path.exists(spy_transcript_path)

    def test_non_spy_transcript_files_created(self):
        """Non-spy transcripts should be written as non_spy_transcript_{player_id}.jsonl."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            # Players 1 and 2 are non-spies (spy is at position 0)
            non_spy_1_path = os.path.join(tmpdir, "non_spy_transcript_1.jsonl")
            non_spy_2_path = os.path.join(tmpdir, "non_spy_transcript_2.jsonl")

            assert os.path.exists(non_spy_1_path)
            assert os.path.exists(non_spy_2_path)

    def test_game_jsonl_still_created(self):
        """Game JSONL events file should still be created."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            game_jsonl_path = os.path.join(tmpdir, "game.jsonl")
            assert os.path.exists(game_jsonl_path)


class TestTranscriptFormat:
    """Test that transcripts are in correct LLM message format."""

    def test_transcript_lines_are_valid_json(self):
        """Each line in transcript should be valid JSON."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")

            with open(spy_transcript_path, "r") as f:
                lines = f.readlines()

            assert len(lines) > 0

            for line in lines:
                message = json.loads(line)
                assert isinstance(message, dict)

    def test_transcript_messages_have_role_and_content(self):
        """Each message should have 'role' and 'content' fields."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")

            with open(spy_transcript_path, "r") as f:
                lines = f.readlines()

            for line in lines:
                message = json.loads(line)
                assert "role" in message
                assert "content" in message
                assert message["role"] in ("user", "assistant")
                assert isinstance(message["content"], str)


class TestTranscriptContent:
    """Test that transcripts contain correct game content."""

    def test_spy_transcript_contains_spy_role_assignment(self):
        """Spy transcript should include spy role assignment."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")

            with open(spy_transcript_path, "r") as f:
                lines = f.readlines()

            messages = [json.loads(line) for line in lines]
            contents = [m["content"] for m in messages]

            # Check that spy role is mentioned
            spy_role_mentioned = any("spy" in content.lower() for content in contents)
            assert spy_role_mentioned

    def test_non_spy_transcript_contains_non_spy_role(self):
        """Non-spy transcript should include location and role."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            # Player 1 is a non-spy
            non_spy_1_path = os.path.join(tmpdir, "non_spy_transcript_1.jsonl")

            with open(non_spy_1_path, "r") as f:
                lines = f.readlines()

            messages = [json.loads(line) for line in lines]
            contents = [m["content"] for m in messages]

            # Check that Bank location is mentioned
            bank_mentioned = any("Bank" in content for content in contents)
            assert bank_mentioned

    def test_transcript_contains_game_result(self):
        """Transcript should include the round_end event with winner."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")

            with open(spy_transcript_path, "r") as f:
                lines = f.readlines()

            messages = [json.loads(line) for line in lines]
            contents = [m["content"] for m in messages]

            # Check that winner is mentioned in the transcript
            winner_mentioned = any("Winner:" in content for content in contents)
            assert winner_mentioned, "Game result (Winner: ...) should be in transcript"

    def test_transcript_contains_game_start(self):
        """Transcript should include game start event."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")

            with open(spy_transcript_path, "r") as f:
                lines = f.readlines()

            messages = [json.loads(line) for line in lines]
            contents = [m["content"] for m in messages]

            # Check that game start is mentioned
            game_start_mentioned = any("game has started" in content.lower() for content in contents)
            assert game_start_mentioned


class TestTranscriptTiming:
    """Test that transcripts are written at game end."""

    def test_transcripts_not_written_before_game_end(self):
        """Transcripts should only be written after game completes."""
        from game import SpyfallGame

        with tempfile.TemporaryDirectory() as tmpdir:
            game = SpyfallGame(
                num_players=3,
                location="Bank",
                spy_position=0,
                output_dir=tmpdir
            )

            # After game creation, transcripts should not exist yet
            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")
            assert not os.path.exists(spy_transcript_path)

            game.setup()

            # After setup, transcripts should still not exist
            assert not os.path.exists(spy_transcript_path)

    def test_transcripts_written_after_game_run(self):
        """Transcripts should be written after game.run() completes."""
        from main import run_game

        with tempfile.TemporaryDirectory() as tmpdir:
            spy_agent = Mock()
            non_spy_agent = Mock()

            def agent_action(player, messages, available_actions, context=None):
                # Transcripts should not exist during game
                spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")
                # Note: This might be tricky to test since we write at end
                # Just verify they exist after run_game completes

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
                output_dir=tmpdir,
                spy_agent=spy_agent,
                non_spy_agent=non_spy_agent,
            )

            # After run_game, all transcripts should exist
            spy_transcript_path = os.path.join(tmpdir, "spy_transcript.jsonl")
            non_spy_1_path = os.path.join(tmpdir, "non_spy_transcript_1.jsonl")
            non_spy_2_path = os.path.join(tmpdir, "non_spy_transcript_2.jsonl")

            assert os.path.exists(spy_transcript_path)
            assert os.path.exists(non_spy_1_path)
            assert os.path.exists(non_spy_2_path)
