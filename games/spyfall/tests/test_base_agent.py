"""Tests for base agent (Step 10)."""

import pytest
from abc import ABC

from agents.base import SpyfallAgent
from models import Action, Player


class TestSpyfallAgentInterface:
    """10.1 SpyfallAgent interface."""

    def test_spyfall_agent_is_abstract(self):
        """SpyfallAgent should be an abstract base class."""
        assert issubclass(SpyfallAgent, ABC)

    def test_spyfall_agent_cannot_be_instantiated(self):
        """SpyfallAgent should not be directly instantiable."""
        with pytest.raises(TypeError):
            SpyfallAgent()

    def test_spyfall_agent_has_get_system_prompt_method(self):
        """SpyfallAgent should have abstract get_system_prompt method."""
        # Create a concrete subclass to test the interface
        class ConcreteAgent(SpyfallAgent):
            def get_system_prompt(self, player: Player) -> str:
                return "test prompt"

            def get_action(
                self,
                player: Player,
                messages: list[dict],
                available_actions: list[str],
            ) -> Action:
                return Action(action_type="pass")

        agent = ConcreteAgent()
        player = Player(id=0, name="TestPlayer", is_spy=True, role="Spy", location=None)

        result = agent.get_system_prompt(player)

        assert isinstance(result, str)

    def test_spyfall_agent_has_get_action_method(self):
        """SpyfallAgent should have abstract get_action method."""
        class ConcreteAgent(SpyfallAgent):
            def get_system_prompt(self, player: Player) -> str:
                return "test prompt"

            def get_action(
                self,
                player: Player,
                messages: list[dict],
                available_actions: list[str],
            ) -> Action:
                return Action(action_type="pass")

        agent = ConcreteAgent()
        player = Player(id=0, name="TestPlayer", is_spy=True, role="Spy", location=None)

        result = agent.get_action(player, [], ["pass"])

        assert isinstance(result, Action)

    def test_subclass_must_implement_get_system_prompt(self):
        """Subclass that doesn't implement get_system_prompt should fail."""
        class IncompleteAgent(SpyfallAgent):
            def get_action(
                self,
                player: Player,
                messages: list[dict],
                available_actions: list[str],
            ) -> Action:
                return Action(action_type="pass")

        with pytest.raises(TypeError):
            IncompleteAgent()

    def test_subclass_must_implement_get_action(self):
        """Subclass that doesn't implement get_action should fail."""
        class IncompleteAgent(SpyfallAgent):
            def get_system_prompt(self, player: Player) -> str:
                return "test"

        with pytest.raises(TypeError):
            IncompleteAgent()
