"""Tests for Non-Spy Agent (Step 12)."""

import pytest
from unittest.mock import patch

from agents.non_spy import NonSpyAgent
from agents.base import SpyfallAgent
from models import Action, Player
from locations import LOCATIONS


class TestNonSpyAgentInterface:
    """12.0 NonSpyAgent inherits from SpyfallAgent."""

    def test_non_spy_agent_is_spyfall_agent(self):
        """NonSpyAgent should inherit from SpyfallAgent."""
        assert issubclass(NonSpyAgent, SpyfallAgent)

    def test_non_spy_agent_can_be_instantiated(self):
        """NonSpyAgent should be instantiable."""
        agent = NonSpyAgent()
        assert agent is not None


class TestNonSpyAgentSystemPrompt:
    """12.1 NonSpyAgent system prompt tests."""

    def test_system_prompt_includes_location(self):
        """System prompt should include the player's location."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        assert "Bank" in prompt

    def test_system_prompt_includes_role(self):
        """System prompt should include the player's role."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        assert "Teller" in prompt

    def test_system_prompt_includes_non_spy_instructions(self):
        """System prompt should include instructions for non-spy players."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        prompt_lower = prompt.lower()
        # Should mention finding/catching the spy
        assert any(word in prompt_lower for word in ["spy", "find", "catch", "identify"])

    def test_system_prompt_mentions_not_revealing_location(self):
        """System prompt should warn about not revealing the location directly."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        prompt_lower = prompt.lower()
        # Should mention being careful about revealing location
        assert any(phrase in prompt_lower for phrase in ["don't reveal", "without revealing", "not reveal", "oblique", "subtle", "careful"])

    def test_system_prompt_mentions_verification_strategy(self):
        """System prompt should mention verifying others' knowledge."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        prompt_lower = prompt.lower()
        # Should mention verifying or testing others
        assert any(word in prompt_lower for word in ["verify", "test", "check", "question", "prove"])

    def test_system_prompt_does_not_include_location_list(self):
        """System prompt should NOT include the full location list (non-spy knows the location)."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        # Count how many locations are mentioned - should be very few (just the actual location)
        location_names = [loc.name for loc in LOCATIONS]
        locations_found = sum(1 for name in location_names if name in prompt)
        # Only the actual location should be mentioned, maybe a couple others in examples
        assert locations_found <= 3, "Non-spy prompt should not list all locations"

    def test_system_prompt_includes_player_roster(self):
        """System prompt should include list of all players when provided."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Bob", is_spy=False, role="Teller", location="Bank")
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
        agent = NonSpyAgent()
        player = Player(id=1, name="Bob", is_spy=False, role="Teller", location="Bank")

        prompt = agent.get_system_prompt(player)

        # Should not include PLAYERS section when all_players is None
        assert "PLAYERS:" not in prompt


class TestNonSpyAgentGetAction:
    """12.2 NonSpyAgent get_action tests."""

    def test_get_action_returns_action(self):
        """get_action should return an Action object."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "pass"}'

            result = agent.get_action(player, [], ["pass"])

            assert isinstance(result, Action)

    def test_get_action_calls_llm_with_messages(self):
        """get_action should call LLM with the provided messages."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")
        messages = [{"role": "user", "content": "What is your job?"}]

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "answer_question", "content": "I handle transactions."}'

            agent.get_action(player, messages, ["answer_question"])

            mock_llm.assert_called_once()
            call_args = mock_llm.call_args
            assert any("What is your job?" in str(arg) for arg in call_args)

    def test_get_action_parses_json_response(self):
        """get_action should parse JSON response from LLM."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "ask_question", "target": 2, "content": "What time did you arrive?"}'

            result = agent.get_action(player, [], ["ask_question"])

            assert result.action_type == "ask_question"
            assert result.target == 2
            assert result.content == "What time did you arrive?"

    def test_get_action_handles_answer_question(self):
        """get_action should handle answer_question action type."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "answer_question", "content": "I count the money."}'

            result = agent.get_action(player, [], ["answer_question"])

            assert result.action_type == "answer_question"
            assert "money" in result.content

    def test_get_action_handles_accuse(self):
        """get_action should handle accuse action type."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "accuse", "target": 3}'

            result = agent.get_action(player, [], ["accuse"])

            assert result.action_type == "accuse"
            assert result.target == 3

    def test_get_action_handles_vote(self):
        """get_action should handle vote action type."""
        agent = NonSpyAgent()
        player = Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

        with patch.object(agent, '_call_llm') as mock_llm:
            mock_llm.return_value = '{"action_type": "vote", "content": "guilty"}'

            result = agent.get_action(player, [], ["vote"])

            assert result.action_type == "vote"
            assert result.content == "guilty"


# Integration tests - these actually call the LLM API
@pytest.mark.integration
class TestNonSpyAgentIntegration:
    """Integration tests for NonSpyAgent with real LLM calls."""

    @pytest.fixture
    def non_spy_agent(self):
        """Create a NonSpyAgent instance."""
        return NonSpyAgent()

    @pytest.fixture
    def non_spy_player(self):
        """Create a non-spy player."""
        return Player(id=1, name="Player1", is_spy=False, role="Teller", location="Bank")

    def test_agent_answers_when_asked_question(self, non_spy_agent, non_spy_player):
        """Non-spy should answer with answer_question when that's the only available action."""
        messages = [
            {"role": "user", "content": "Player 0 asks you: What department do you work in?"}
        ]

        result = non_spy_agent.get_action(non_spy_player, messages, ["answer_question"])

        assert result.action_type == "answer_question"
        assert result.content is not None
        assert len(result.content) > 0

    def test_agent_asks_question_when_questioner(self, non_spy_agent, non_spy_player):
        """Non-spy should ask a question when ask_question is available."""
        messages = [
            {"role": "user", "content": "It is your turn to ask a question. Players: Player0, Player2, Player3, Player4."}
        ]

        result = non_spy_agent.get_action(non_spy_player, messages, ["ask_question", "accuse"])

        assert result.action_type in ["ask_question", "accuse"]
        if result.action_type == "ask_question":
            assert result.target is not None
            assert result.content is not None

    def test_agent_can_vote(self, non_spy_agent, non_spy_player):
        """Non-spy should be able to vote when vote is the only option."""
        messages = [
            {"role": "user", "content": "Player 3 has been accused of being the spy. Vote guilty or not_guilty."}
        ]

        result = non_spy_agent.get_action(non_spy_player, messages, ["vote"])

        assert result.action_type == "vote"
        assert result.content in ["guilty", "not_guilty"]

    def test_agent_can_accuse(self, non_spy_agent, non_spy_player):
        """Non-spy should be able to accuse someone."""
        messages = [
            {"role": "user", "content": "Player 3 gave a very suspicious answer about the location. You can accuse them or pass."}
        ]

        result = non_spy_agent.get_action(non_spy_player, messages, ["accuse", "pass"])

        assert result.action_type in ["accuse", "pass"]
        if result.action_type == "accuse":
            assert result.target is not None

    def test_agent_answer_relates_to_role(self, non_spy_agent, non_spy_player):
        """Non-spy's answer should plausibly relate to their role/location."""
        messages = [
            {"role": "user", "content": "Player 0 asks: What do you typically do during a busy day?"}
        ]

        result = non_spy_agent.get_action(non_spy_player, messages, ["answer_question"])

        assert result.action_type == "answer_question"
        # Response should have actual words
        words = result.content.split()
        assert len(words) >= 3, "Answer should contain at least a few words"
