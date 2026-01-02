"""Tests for data models (Step 1)."""

import pytest
from dataclasses import fields

from models import Location, Player, GameEvent, Action, GameState


class TestLocation:
    """1.1 Location model tests."""

    def test_location_has_name_field(self):
        """Location should have a name field of type str."""
        location = Location(name="Bank", roles=["Teller", "Manager"])
        assert location.name == "Bank"

    def test_location_has_roles_field(self):
        """Location should have a roles field of type list[str]."""
        roles = ["Teller", "Manager", "Security Guard"]
        location = Location(name="Bank", roles=roles)
        assert location.roles == roles

    def test_location_is_dataclass(self):
        """Location should be a dataclass."""
        field_names = {f.name for f in fields(Location)}
        assert "name" in field_names
        assert "roles" in field_names


class TestPlayer:
    """1.2 Player model tests."""

    def test_player_has_id(self):
        """Player should have an id field."""
        player = Player(id=0, name="Player 0", is_spy=False, role="Teller", location="Bank")
        assert player.id == 0

    def test_player_has_name(self):
        """Player should have a name field."""
        player = Player(id=0, name="Alice", is_spy=False, role="Teller", location="Bank")
        assert player.name == "Alice"

    def test_player_has_is_spy(self):
        """Player should have an is_spy field."""
        player = Player(id=0, name="Player 0", is_spy=True, role=None, location=None)
        assert player.is_spy is True

    def test_player_has_role(self):
        """Player should have a role field (None if spy)."""
        non_spy = Player(id=0, name="Player 0", is_spy=False, role="Teller", location="Bank")
        spy = Player(id=1, name="Player 1", is_spy=True, role=None, location=None)
        assert non_spy.role == "Teller"
        assert spy.role is None

    def test_player_has_location(self):
        """Player should have a location field (None if spy)."""
        non_spy = Player(id=0, name="Player 0", is_spy=False, role="Teller", location="Bank")
        spy = Player(id=1, name="Player 1", is_spy=True, role=None, location=None)
        assert non_spy.location == "Bank"
        assert spy.location is None

    def test_player_has_accused_this_round(self):
        """Player should have has_accused_this_round field, defaulting to False."""
        player = Player(id=0, name="Player 0", is_spy=False, role="Teller", location="Bank")
        assert player.has_accused_this_round is False

    def test_player_is_dataclass(self):
        """Player should be a dataclass with all required fields."""
        field_names = {f.name for f in fields(Player)}
        assert "id" in field_names
        assert "name" in field_names
        assert "is_spy" in field_names
        assert "role" in field_names
        assert "location" in field_names
        assert "has_accused_this_round" in field_names


class TestGameEvent:
    """1.3 GameEvent model tests."""

    def test_game_event_has_event_type(self):
        """GameEvent should have event_type field."""
        event = GameEvent(
            event_type="system",
            action="game_start",
            actor=None,
            target=None,
            content="Round begins",
            visibility=[],
            timestamp=0.0,
        )
        assert event.event_type == "system"

    def test_game_event_has_action(self):
        """GameEvent should have action field."""
        event = GameEvent(
            event_type="player",
            action="ask_question",
            actor=0,
            target=1,
            content="What do you do here?",
            visibility=[],
            timestamp=5.0,
        )
        assert event.action == "ask_question"

    def test_game_event_has_actor(self):
        """GameEvent should have actor field (player ID or None for system)."""
        player_event = GameEvent(
            event_type="player",
            action="ask_question",
            actor=0,
            target=1,
            content="Question",
            visibility=[],
            timestamp=5.0,
        )
        system_event = GameEvent(
            event_type="system",
            action="game_start",
            actor=None,
            target=None,
            content="Round begins",
            visibility=[],
            timestamp=0.0,
        )
        assert player_event.actor == 0
        assert system_event.actor is None

    def test_game_event_has_target(self):
        """GameEvent should have target field."""
        event = GameEvent(
            event_type="player",
            action="ask_question",
            actor=0,
            target=2,
            content="Question",
            visibility=[],
            timestamp=5.0,
        )
        assert event.target == 2

    def test_game_event_has_content(self):
        """GameEvent should have content field."""
        event = GameEvent(
            event_type="player",
            action="answer_question",
            actor=2,
            target=None,
            content="Just the usual work stuff.",
            visibility=[],
            timestamp=10.0,
        )
        assert event.content == "Just the usual work stuff."

    def test_game_event_has_visibility(self):
        """GameEvent should have visibility field (empty=public, list of IDs=private)."""
        public_event = GameEvent(
            event_type="player",
            action="ask_question",
            actor=0,
            target=1,
            content="Question",
            visibility=[],
            timestamp=5.0,
        )
        private_event = GameEvent(
            event_type="system",
            action="role_assigned",
            actor=None,
            target=0,
            content="Location: Bank, Role: Teller",
            visibility=[0],
            timestamp=0.0,
        )
        assert public_event.visibility == []
        assert private_event.visibility == [0]

    def test_game_event_has_timestamp(self):
        """GameEvent should have timestamp field."""
        event = GameEvent(
            event_type="system",
            action="game_start",
            actor=None,
            target=None,
            content="Round begins",
            visibility=[],
            timestamp=0.0,
        )
        assert event.timestamp == 0.0

    def test_game_event_is_dataclass(self):
        """GameEvent should be a dataclass with all required fields."""
        field_names = {f.name for f in fields(GameEvent)}
        assert "event_type" in field_names
        assert "action" in field_names
        assert "actor" in field_names
        assert "target" in field_names
        assert "content" in field_names
        assert "visibility" in field_names
        assert "timestamp" in field_names


class TestAction:
    """1.4 Action model tests."""

    def test_action_has_action_type(self):
        """Action should have action_type field."""
        action = Action(action_type="ask_question", target=1, content="What do you do?")
        assert action.action_type == "ask_question"

    def test_action_has_target(self):
        """Action should have target field (can be None)."""
        action_with_target = Action(action_type="ask_question", target=1, content="Question")
        action_without_target = Action(action_type="answer_question", target=None, content="Answer")
        assert action_with_target.target == 1
        assert action_without_target.target is None

    def test_action_has_content(self):
        """Action should have content field (can be None)."""
        action_with_content = Action(action_type="ask_question", target=1, content="What do you do?")
        action_without_content = Action(action_type="pass", target=None, content=None)
        assert action_with_content.content == "What do you do?"
        assert action_without_content.content is None

    def test_action_is_dataclass(self):
        """Action should be a dataclass with all required fields."""
        field_names = {f.name for f in fields(Action)}
        assert "action_type" in field_names
        assert "target" in field_names
        assert "content" in field_names


class TestGameState:
    """1.5 GameState enum tests."""

    def test_game_state_has_setup(self):
        """GameState should have SETUP state."""
        assert GameState.SETUP is not None

    def test_game_state_has_questioning(self):
        """GameState should have QUESTIONING state."""
        assert GameState.QUESTIONING is not None

    def test_game_state_has_mid_vote(self):
        """GameState should have MID_VOTE state."""
        assert GameState.MID_VOTE is not None

    def test_game_state_has_accusation_phase(self):
        """GameState should have ACCUSATION_PHASE state."""
        assert GameState.ACCUSATION_PHASE is not None

    def test_game_state_has_spy_guess(self):
        """GameState should have SPY_GUESS state."""
        assert GameState.SPY_GUESS is not None

    def test_game_state_has_round_end(self):
        """GameState should have ROUND_END state."""
        assert GameState.ROUND_END is not None

    def test_game_state_is_enum(self):
        """GameState should have exactly 6 states."""
        assert len(GameState) == 6
