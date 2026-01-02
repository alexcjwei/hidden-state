"""Tests for game setup (Step 3)."""

import pytest
from unittest.mock import patch

from game import SpyfallGame
from models import Location, Player, GameEvent, GameState
from locations import LOCATIONS, get_location


class TestGameInitialization:
    """3.1 Game initialization tests."""

    def test_game_initializes_with_default_num_players(self):
        """SpyfallGame should default to 5 players."""
        game = SpyfallGame()
        assert game.num_players == 5

    def test_game_initializes_with_custom_num_players(self):
        """SpyfallGame should accept custom number of players."""
        game = SpyfallGame(num_players=7)
        assert game.num_players == 7

    def test_game_initializes_with_location_none(self):
        """SpyfallGame should accept location=None (random)."""
        game = SpyfallGame(location=None)
        assert game._location_name is None

    def test_game_initializes_with_specific_location(self):
        """SpyfallGame should accept specific location name."""
        game = SpyfallGame(location="Bank")
        assert game._location_name == "Bank"

    def test_game_initializes_with_spy_position_none(self):
        """SpyfallGame should accept spy_position=None (random)."""
        game = SpyfallGame(spy_position=None)
        assert game._spy_position is None

    def test_game_initializes_with_specific_spy_position(self):
        """SpyfallGame should accept specific spy position."""
        game = SpyfallGame(spy_position=2)
        assert game._spy_position == 2

    def test_game_starts_in_setup_state(self):
        """SpyfallGame should start in SETUP state."""
        game = SpyfallGame()
        assert game.state == GameState.SETUP

    def test_game_initializes_empty_events(self):
        """SpyfallGame should start with empty events list."""
        game = SpyfallGame()
        assert game.events == []

    def test_game_initializes_empty_players(self):
        """SpyfallGame should start with empty players list."""
        game = SpyfallGame()
        assert game.players == []


class TestSetupAssignsLocation:
    """3.2 Setup assigns location tests."""

    def test_setup_assigns_random_location_when_none(self):
        """setup() should assign a random location when location=None."""
        game = SpyfallGame(location=None)
        game.setup()
        assert game.location is not None
        assert isinstance(game.location, Location)
        assert game.location in LOCATIONS

    def test_setup_assigns_specific_location_when_provided(self):
        """setup() should assign the specified location."""
        game = SpyfallGame(location="Bank")
        game.setup()
        assert game.location.name == "Bank"

    def test_setup_raises_for_invalid_location(self):
        """setup() should raise ValueError for invalid location name."""
        game = SpyfallGame(location="Nonexistent Place")
        with pytest.raises(ValueError):
            game.setup()


class TestSetupAssignsSpy:
    """3.3 Setup assigns spy tests."""

    def test_setup_assigns_exactly_one_spy(self):
        """setup() should assign exactly one spy."""
        game = SpyfallGame(num_players=5)
        game.setup()
        spy_count = sum(1 for p in game.players if p.is_spy)
        assert spy_count == 1

    def test_setup_assigns_random_spy_when_none(self):
        """setup() should assign spy randomly when spy_position=None."""
        game = SpyfallGame(num_players=5, spy_position=None)
        game.setup()
        spy = next(p for p in game.players if p.is_spy)
        assert spy is not None
        assert 0 <= spy.id < 5

    def test_setup_assigns_specific_spy_when_provided(self):
        """setup() should assign spy at specified position."""
        game = SpyfallGame(num_players=5, spy_position=2)
        game.setup()
        assert game.players[2].is_spy is True
        # Other players should not be spies
        for i, player in enumerate(game.players):
            if i != 2:
                assert player.is_spy is False

    def test_setup_creates_correct_number_of_players(self):
        """setup() should create the correct number of players."""
        game = SpyfallGame(num_players=6)
        game.setup()
        assert len(game.players) == 6

    def test_setup_assigns_player_ids_sequentially(self):
        """setup() should assign player IDs from 0 to num_players-1."""
        game = SpyfallGame(num_players=5)
        game.setup()
        for i, player in enumerate(game.players):
            assert player.id == i

    def test_setup_assigns_player_names(self):
        """setup() should assign names to all players."""
        game = SpyfallGame(num_players=5)
        game.setup()
        for player in game.players:
            assert player.name is not None
            assert len(player.name) > 0

    def test_setup_assigns_human_names(self):
        """setup() should assign human names like Alice, Bob, Charlie."""
        game = SpyfallGame(num_players=5)
        game.setup()
        # Expected names for first 5 players
        expected_names = ["Alice", "Bob", "Charlie", "David", "Eve"]
        for i, player in enumerate(game.players):
            assert player.name == expected_names[i]

    def test_setup_assigns_unique_names(self):
        """setup() should assign unique names to each player."""
        game = SpyfallGame(num_players=8)
        game.setup()
        names = [player.name for player in game.players]
        assert len(names) == len(set(names))  # All names are unique


class TestSetupAssignsRoles:
    """3.4 Setup assigns roles to non-spies tests."""

    def test_spy_has_no_role(self):
        """Spy should have role=None."""
        game = SpyfallGame(num_players=5, spy_position=0)
        game.setup()
        spy = game.players[0]
        assert spy.is_spy is True
        assert spy.role is None

    def test_spy_has_no_location(self):
        """Spy should have location=None."""
        game = SpyfallGame(num_players=5, spy_position=0)
        game.setup()
        spy = game.players[0]
        assert spy.location is None

    def test_non_spies_have_roles(self):
        """Non-spies should have roles from the location."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        bank = get_location("Bank")
        for player in game.players:
            if not player.is_spy:
                assert player.role is not None
                assert player.role in bank.roles

    def test_non_spies_have_location(self):
        """Non-spies should have the location name."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        for player in game.players:
            if not player.is_spy:
                assert player.location == "Bank"

    def test_non_spy_roles_are_unique(self):
        """Each non-spy should have a unique role."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        non_spy_roles = [p.role for p in game.players if not p.is_spy]
        assert len(non_spy_roles) == len(set(non_spy_roles))


class TestSetupEmitsRoleAssignedEvents:
    """3.5 Setup emits role_assigned events tests."""

    def test_setup_emits_role_assigned_for_each_player(self):
        """setup() should emit a role_assigned event for each player."""
        game = SpyfallGame(num_players=5)
        game.setup()
        role_events = [e for e in game.events if e.action == "role_assigned"]
        assert len(role_events) == 5

    def test_role_assigned_events_are_system_type(self):
        """role_assigned events should have event_type='system'."""
        game = SpyfallGame(num_players=5)
        game.setup()
        role_events = [e for e in game.events if e.action == "role_assigned"]
        for event in role_events:
            assert event.event_type == "system"

    def test_role_assigned_events_are_private(self):
        """role_assigned events should only be visible to the target player."""
        game = SpyfallGame(num_players=5)
        game.setup()
        role_events = [e for e in game.events if e.action == "role_assigned"]
        for event in role_events:
            assert len(event.visibility) == 1
            assert event.target in event.visibility

    def test_role_assigned_event_contains_role_info_for_non_spy(self):
        """role_assigned event for non-spy should contain location and role."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        # Get role_assigned event for player 1 (non-spy)
        event = next(e for e in game.events if e.action == "role_assigned" and e.target == 1)
        assert "Bank" in event.content
        assert game.players[1].role in event.content

    def test_role_assigned_event_contains_spy_info(self):
        """role_assigned event for spy should indicate spy status."""
        game = SpyfallGame(num_players=5, spy_position=0)
        game.setup()
        # Get role_assigned event for player 0 (spy)
        event = next(e for e in game.events if e.action == "role_assigned" and e.target == 0)
        # Should indicate they are the spy, not reveal location
        assert "spy" in event.content.lower()


class TestSetupEmitsGameStartEvent:
    """3.6 Setup emits game_start event tests."""

    def test_setup_emits_game_start_event(self):
        """setup() should emit a game_start event."""
        game = SpyfallGame(num_players=5)
        game.setup()
        game_start_events = [e for e in game.events if e.action == "game_start"]
        assert len(game_start_events) == 1

    def test_game_start_event_is_system_type(self):
        """game_start event should have event_type='system'."""
        game = SpyfallGame(num_players=5)
        game.setup()
        event = next(e for e in game.events if e.action == "game_start")
        assert event.event_type == "system"

    def test_game_start_event_is_public(self):
        """game_start event should be public (visibility=[])."""
        game = SpyfallGame(num_players=5)
        game.setup()
        event = next(e for e in game.events if e.action == "game_start")
        assert event.visibility == []

    def test_game_start_event_has_timestamp(self):
        """game_start event should have a timestamp."""
        game = SpyfallGame(num_players=5)
        game.setup()
        event = next(e for e in game.events if e.action == "game_start")
        assert event.timestamp is not None
        assert isinstance(event.timestamp, float)

    def test_setup_transitions_to_questioning_state(self):
        """setup() should transition game state to QUESTIONING."""
        game = SpyfallGame(num_players=5)
        game.setup()
        assert game.state == GameState.QUESTIONING

    def test_setup_sets_initial_questioner(self):
        """setup() should set the initial questioner (random player)."""
        game = SpyfallGame(num_players=5)
        game.setup()
        assert game.current_questioner is not None
        assert 0 <= game.current_questioner < 5
