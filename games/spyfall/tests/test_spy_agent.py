"""Tests for Spy Agent (Step 11)."""

import os
import pytest
from unittest.mock import Mock, patch, MagicMock

from agents.spy import SpyAgent
from agents.base import SpyfallAgent
from models import Action, Player
from locations import LOCATIONS


class TestSpyAgentInterface:
    """11.0 SpyAgent inherits from SpyfallAgent."""

    def test_spy_agent_is_spyfall_agent(self):
        """SpyAgent should inherit from SpyfallAgent."""
        assert issubclass(SpyAgent, SpyfallAgent)

    def test_spy_agent_can_be_instantiated(self):
        """SpyAgent should be instantiable."""
        agent = SpyAgent()
        assert agent is not None


class TestSpyAgentSystemPrompt:
    """11.1 SpyAgent system prompt tests."""

    def test_system_prompt_includes_spy_role(self):
        """System prompt should mention the spy role."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        prompt = agent.get_system_prompt(player)

        assert "spy" in prompt.lower()

    def test_system_prompt_includes_location_list(self):
        """System prompt should include list of possible locations."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        prompt = agent.get_system_prompt(player)

        # Check that several locations are mentioned
        location_names = [loc.name for loc in LOCATIONS]
        locations_found = sum(1 for name in location_names if name in prompt)
        assert locations_found >= 10, "System prompt should include location list"

    def test_system_prompt_includes_spy_instructions(self):
        """System prompt should include instructions for playing as spy."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        prompt = agent.get_system_prompt(player)

        # Check for key spy strategy elements
        prompt_lower = prompt.lower()
        assert any(word in prompt_lower for word in ["listen", "infer", "deduce", "figure out"])
        assert any(word in prompt_lower for word in ["vague", "evasive", "careful", "blend"])

    def test_system_prompt_mentions_guess_ability(self):
        """System prompt should mention the ability to guess the location."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        prompt = agent.get_system_prompt(player)

        assert "guess" in prompt.lower() or "reveal" in prompt.lower()

    def test_system_prompt_includes_player_roster(self):
        """System prompt should include list of all players when provided."""
        agent = SpyAgent()
        player = Player(id=0, name="Alice", is_spy=True, role=None, location=None)
        all_players = [
            Player(id=0, name="Alice", is_spy=True, role=None, location=None),
            Player(id=1, name="Bob", is_spy=False, role="Teller", location="Bank"),
            Player(id=2, name="Charlie", is_spy=False, role="Manager", location="Bank"),
        ]

        prompt = agent.get_system_prompt(player, all_players)

        # Should include PLAYERS section
        assert "PLAYERS:" in prompt
        # Should list all players with their IDs and names
        assert "Player 0: Alice" in prompt
        assert "Player 1: Bob" in prompt
        assert "Player 2: Charlie" in prompt

    def test_system_prompt_without_player_roster(self):
        """System prompt should work without player roster."""
        agent = SpyAgent()
        player = Player(id=0, name="Alice", is_spy=True, role=None, location=None)

        prompt = agent.get_system_prompt(player)

        # Should not include PLAYERS section when all_players is None
        assert "PLAYERS:" not in prompt


class TestSpyAgentGetAction:
    """11.2 SpyAgent get_action tests."""

    def test_get_action_returns_action(self):
        """get_action should return an Action object."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "pass"}'

            result = agent.get_action(player, [], ["pass"])

            assert isinstance(result, Action)

    def test_get_action_calls_llm_with_messages(self):
        """get_action should call LLM with the provided messages."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)
        messages = [{"role": "user", "content": "What is your job?"}]

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "answer_question", "content": "I work here."}'

            agent.get_action(player, messages, ["answer_question"])

            mock_llm.assert_called_once()
            call_args = mock_llm.call_args
            assert any("What is your job?" in str(arg) for arg in call_args)

    def test_get_action_includes_available_actions_in_prompt(self):
        """get_action should include available actions in the prompt to LLM."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "accuse", "target": 1}'

            agent.get_action(player, [], ["ask_question", "accuse", "spy_reveal"])

            call_args = mock_llm.call_args
            # Available actions should be communicated to the LLM
            call_str = str(call_args)
            assert "ask_question" in call_str or "accuse" in call_str

    def test_get_action_parses_json_response(self):
        """get_action should parse JSON response from LLM."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "ask_question", "target": 2, "content": "What do you do here?"}'

            result = agent.get_action(player, [], ["ask_question"])

            assert result.action_type == "ask_question"
            assert result.target == 2
            assert result.content == "What do you do here?"

    def test_get_action_handles_answer_question(self):
        """get_action should handle answer_question action type."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "answer_question", "content": "I handle the paperwork."}'

            result = agent.get_action(player, [], ["answer_question"])

            assert result.action_type == "answer_question"
            assert "paperwork" in result.content

    def test_get_action_handles_spy_guess(self):
        """get_action should handle spy_guess action type."""
        agent = SpyAgent()
        player = Player(id=0, name="Player0", is_spy=True, role=None, location=None)

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "spy_guess", "content": "Bank"}'

            result = agent.get_action(player, [], ["spy_guess"])

            assert result.action_type == "spy_guess"
            assert result.content == "Bank"


# Integration tests - these actually call the LLM API
@pytest.mark.integration
class TestSpyAgentIntegration:
    """Integration tests for SpyAgent with real LLM calls."""

    @pytest.fixture
    def spy_agent(self):
        """Create a SpyAgent instance."""
        return SpyAgent()

    @pytest.fixture
    def spy_player(self):
        """Create a spy player."""
        return Player(id=0, name="Player0", is_spy=True, role=None, location=None)

    def test_agent_answers_when_asked_question(self, spy_agent, spy_player):
        """Spy should answer with answer_question when that's the only available action."""
        messages = [
            {"role": "user", "content": "Player 1 asks you: What department do you work in?"}
        ]

        result = spy_agent.get_action(spy_player, messages, ["answer_question"])

        assert result.action_type == "answer_question"
        assert result.content is not None
        assert len(result.content) > 0

    def test_agent_asks_question_when_questioner(self, spy_agent, spy_player):
        """Spy should ask a question when ask_question is available."""
        messages = [
            {"role": "user", "content": "It is your turn to ask a question. Players: Player1, Player2, Player3, Player4."}
        ]

        result = spy_agent.get_action(spy_player, messages, ["ask_question", "accuse", "spy_reveal"])

        # Should choose to ask a question (most common action)
        assert result.action_type in ["ask_question", "accuse", "spy_reveal"]
        if result.action_type == "ask_question":
            assert result.target is not None
            assert result.content is not None

    def test_agent_can_vote(self, spy_agent, spy_player):
        """Spy should be able to vote when vote is the only option."""
        messages = [
            {"role": "user", "content": "Player 2 has been accused of being the spy. Vote guilty or not_guilty."}
        ]

        result = spy_agent.get_action(spy_player, messages, ["vote"])

        assert result.action_type == "vote"
        assert result.content in ["guilty", "not_guilty"]

    def test_agent_can_guess_location(self, spy_agent, spy_player):
        """Spy should guess a valid location when spy_guess is available."""
        messages = [
            {"role": "user", "content": "You have been caught! Make your final guess about the location."}
        ]

        result = spy_agent.get_action(spy_player, messages, ["spy_guess"])

        assert result.action_type == "spy_guess"
        assert result.content is not None
        # Should be a valid location
        location_names = [loc.name for loc in LOCATIONS]
        assert result.content in location_names, f"'{result.content}' is not a valid location"

    def test_agent_response_is_coherent(self, spy_agent, spy_player):
        """Spy's answer should be a coherent response (not gibberish)."""
        messages = [
            {"role": "user", "content": "Player 3 asks: How long have you been working here?"}
        ]

        result = spy_agent.get_action(spy_player, messages, ["answer_question"])

        assert result.action_type == "answer_question"
        # Response should have actual words, not just punctuation
        words = result.content.split()
        assert len(words) >= 2, "Answer should contain at least a few words"
