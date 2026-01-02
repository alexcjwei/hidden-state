"""Tests for message building (Step 5)."""

import pytest

from game import SpyfallGame
from models import GameEvent, GameState


class TestBuildMessagesBasic:
    """5.1 build_messages converts events to LLM format tests."""

    def test_build_messages_returns_list(self):
        """build_messages should return a list."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        messages = game.build_messages(0)
        assert isinstance(messages, list)

    def test_build_messages_returns_dicts(self):
        """build_messages should return a list of dicts."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        messages = game.build_messages(0)
        for msg in messages:
            assert isinstance(msg, dict)

    def test_build_messages_dicts_have_role_and_content(self):
        """Each message dict should have 'role' and 'content' keys."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        messages = game.build_messages(0)
        for msg in messages:
            assert "role" in msg
            assert "content" in msg

    def test_build_messages_only_includes_visible_events(self):
        """build_messages should only include events visible to the player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Each player should see 2 events: their role_assigned + game_start
        messages = game.build_messages(0)
        assert len(messages) == 2

    def test_build_messages_preserves_event_order(self):
        """build_messages should preserve chronological event order."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        messages = game.build_messages(0)
        # role_assigned comes before game_start
        assert "spy" in messages[0]["content"].lower()  # Player 0 is spy
        assert "game has started" in messages[1]["content"].lower()


class TestBuildMessagesRoleAssignment:
    """5.2 build_messages assigns correct message roles tests."""

    def test_system_events_are_user_messages(self):
        """System events should become user messages."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        messages = game.build_messages(0)
        # All events after setup are system events
        for msg in messages:
            assert msg["role"] == "user"

    def test_own_actions_become_assistant_messages(self):
        """Player's own actions should become assistant messages."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Add a player action event (actor=0 for player 0)
        player_action = GameEvent(
            event_type="action",
            action="ask_question",
            actor=0,
            target=1,
            content="Where were you last night?",
            visibility=[],  # Public
            timestamp=999.0,
        )
        game.events.append(player_action)

        messages = game.build_messages(0)
        # Last message should be the player's action as assistant
        assert messages[-1]["role"] == "assistant"
        assert "Where were you last night?" in messages[-1]["content"]

    def test_other_player_actions_become_user_messages(self):
        """Other players' actions should become user messages."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Add another player's action
        other_action = GameEvent(
            event_type="action",
            action="ask_question",
            actor=1,  # Different player
            target=2,
            content="What is your job here?",
            visibility=[],  # Public
            timestamp=999.0,
        )
        game.events.append(other_action)

        messages = game.build_messages(0)
        # Player 0 should see player 1's action as a user message
        assert messages[-1]["role"] == "user"
        assert "What is your job here?" in messages[-1]["content"]

    def test_mixed_actions_correct_roles(self):
        """Mixed own and other actions should have correct roles."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Add player 1's action
        action1 = GameEvent(
            event_type="action",
            action="ask_question",
            actor=1,
            target=0,
            content="Question from player 1",
            visibility=[],
            timestamp=998.0,
        )
        game.events.append(action1)

        # Add player 0's action (own action)
        action2 = GameEvent(
            event_type="action",
            action="answer_question",
            actor=0,
            target=None,
            content="Answer from player 0",
            visibility=[],
            timestamp=999.0,
        )
        game.events.append(action2)

        messages = game.build_messages(0)
        # Second to last: other player's action -> user
        # Last: own action -> assistant
        assert messages[-2]["role"] == "user"
        assert messages[-1]["role"] == "assistant"

    def test_content_includes_event_content(self):
        """Message content should include the event content."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Verify role_assigned content is included
        messages = game.build_messages(0)
        role_msg = messages[0]
        assert "spy" in role_msg["content"].lower()


class TestGetValidTargets:
    """Tests for get_valid_targets method."""

    def test_get_valid_targets_returns_list(self):
        """get_valid_targets should return a list of player IDs."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 1
        game.last_questioner = 2

        targets = game.get_valid_targets(1)
        assert isinstance(targets, list)

    def test_get_valid_targets_excludes_self(self):
        """get_valid_targets should not include the player themselves."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 1
        game.last_questioner = None

        targets = game.get_valid_targets(1)
        assert 1 not in targets

    def test_get_valid_targets_excludes_last_questioner(self):
        """get_valid_targets should not include the last questioner."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 1
        game.last_questioner = 2

        targets = game.get_valid_targets(1)
        assert 2 not in targets

    def test_get_valid_targets_includes_valid_players(self):
        """get_valid_targets should include valid players."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 1
        game.last_questioner = 2

        targets = game.get_valid_targets(1)
        # Player 1 can only ask Player 0 (can't ask self=1 or last_questioner=2)
        assert targets == [0]

    def test_get_valid_targets_multiple_valid(self):
        """get_valid_targets should include all valid players."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.last_questioner = 1

        targets = game.get_valid_targets(2)
        # Player 2 can ask Players 0, 3, 4 (can't ask self=2 or last_questioner=1)
        assert sorted(targets) == [0, 3, 4]


class TestEventMessagesUsePlayerNames:
    """Tests that event messages use human names instead of 'Player 0' format."""

    def test_ask_question_event_uses_player_names(self):
        """ask_question events should use player names like 'Alice asks Bob:'."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()

        # Player 0 (Alice) asks Player 1 (Bob) a question - let the game create the event
        from models import Action
        game.current_questioner = 0
        action = Action(
            action_type="ask_question",
            target=1,
            content="What do you do here?"
        )
        game.apply_action(0, action)

        # Check the last event created by apply_action
        last_event = game.events[-1]
        # Should contain "Alice asks Bob:" not "Player 0 asks Player 1:"
        assert "Alice asks Bob:" in last_event.content
        assert "Player 0 asks Player 1:" not in last_event.content

    def test_answer_question_event_uses_player_names(self):
        """answer_question events should use player names like 'Alice answers:'."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()

        # First, set up for an answer (need a question first)
        game.current_questioner = 0
        game.current_target = 1

        # Player 1 (Bob) answers a question - let the game create the event
        from models import Action
        action = Action(
            action_type="answer_question",
            content="I work at the counter."
        )
        game.apply_action(1, action)

        # Check the last event created by apply_action
        last_event = game.events[-1]
        # Should contain "Bob answers:" not "Player 1 answers:"
        assert "Bob answers:" in last_event.content
        assert "Player 1 answers:" not in last_event.content
