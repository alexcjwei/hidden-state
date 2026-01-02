"""Tests for event visibility (Step 4)."""

import pytest

from game import SpyfallGame
from models import GameEvent, GameState


class TestGetVisibleEventsPublic:
    """4.1 Public events visible to all tests."""

    def test_public_event_visible_to_all_players(self):
        """Events with visibility=[] should be visible to all players."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # game_start event is public (visibility=[])
        for player_id in range(5):
            visible = game.get_visible_events(player_id)
            game_start_events = [e for e in visible if e.action == "game_start"]
            assert len(game_start_events) == 1

    def test_get_visible_events_returns_list(self):
        """get_visible_events should return a list of GameEvent."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        visible = game.get_visible_events(0)
        assert isinstance(visible, list)
        for event in visible:
            assert isinstance(event, GameEvent)

    def test_get_visible_events_preserves_event_order(self):
        """get_visible_events should preserve chronological order."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        visible = game.get_visible_events(0)
        timestamps = [e.timestamp for e in visible]
        assert timestamps == sorted(timestamps)


class TestGetVisibleEventsPrivate:
    """4.2 Private events only visible to target tests."""

    def test_private_event_visible_to_target(self):
        """Events with visibility=[player_id] should be visible to that player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # role_assigned events are private to each player
        visible = game.get_visible_events(0)
        role_events = [e for e in visible if e.action == "role_assigned"]

        # Player 0 should see their own role_assigned event
        assert len(role_events) == 1
        assert role_events[0].target == 0

    def test_private_event_not_visible_to_others(self):
        """Events with visibility=[player_id] should NOT be visible to other players."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 1 should not see Player 0's role_assigned event
        visible = game.get_visible_events(1)
        role_events = [e for e in visible if e.action == "role_assigned"]

        # Player 1 should only see their own role_assigned event
        assert len(role_events) == 1
        assert role_events[0].target == 1

    def test_each_player_sees_only_own_role_assigned(self):
        """Each player should see only their own role_assigned event."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        for player_id in range(5):
            visible = game.get_visible_events(player_id)
            role_events = [e for e in visible if e.action == "role_assigned"]

            assert len(role_events) == 1
            assert role_events[0].target == player_id
            assert player_id in role_events[0].visibility

    def test_multiple_visibility_includes_all_listed(self):
        """Events with visibility=[p1, p2] should be visible to both."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Add a custom event visible to players 0 and 2
        custom_event = GameEvent(
            event_type="system",
            action="test_event",
            actor=None,
            target=None,
            content="Test content",
            visibility=[0, 2],
            timestamp=999.0,
        )
        game.events.append(custom_event)

        # Player 0 should see it
        visible_0 = game.get_visible_events(0)
        assert any(e.action == "test_event" for e in visible_0)

        # Player 2 should see it
        visible_2 = game.get_visible_events(2)
        assert any(e.action == "test_event" for e in visible_2)

        # Player 1 should NOT see it
        visible_1 = game.get_visible_events(1)
        assert not any(e.action == "test_event" for e in visible_1)

    def test_player_sees_correct_total_events(self):
        """Player should see their private events plus all public events."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # After setup: 5 role_assigned (each private) + 1 game_start (public)
        # Each player should see: 1 role_assigned + 1 game_start = 2 events
        for player_id in range(5):
            visible = game.get_visible_events(player_id)
            assert len(visible) == 2
