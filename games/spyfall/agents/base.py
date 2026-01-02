"""Base agent interface for Spyfall."""

from abc import ABC, abstractmethod
from typing import Optional

from models import Action, Player


class SpyfallAgent(ABC):
    """Stateless agent - all state lives in Game."""

    @abstractmethod
    def get_system_prompt(self, player: Player) -> str:
        """Return the system prompt for this agent type."""

    @abstractmethod
    def get_action(
        self,
        player: Player,
        messages: list[dict],
        available_actions: list[str],
        context: Optional[dict] = None,
    ) -> Action:
        """Get the next action from the agent.

        Args:
            player: The player this agent controls
            messages: Conversation history constructed from game events
            available_actions: List of valid action types
            context: Optional additional context (e.g., valid_targets for ask_question)

        Returns:
            The action to take
        """
