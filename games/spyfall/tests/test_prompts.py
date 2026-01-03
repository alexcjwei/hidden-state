"""Tests for prompt loading and versioning system."""

import pytest
from pathlib import Path

from prompts import load_prompt, get_latest_version


class TestPromptLoading:
    """Test prompt loading from versioned template files."""

    def test_load_spy_prompt_v1(self):
        """Load spy prompt v1 with minimal variables."""
        prompt = load_prompt(
            agent_type="spy",
            version=1,
            location_list="Bank, Airport, School",
            player_roster="",
            player_name="Alice",
            player_id=0,
        )

        assert "You are playing Spyfall as the SPY" in prompt
        assert "You do NOT know the location" in prompt
        assert "Bank, Airport, School" in prompt
        assert "Alice" in prompt
        assert "Player 0" in prompt
        assert "action_type" in prompt  # JSON format instructions

    def test_load_non_spy_prompt_v1(self):
        """Load non-spy prompt v1 with all variables."""
        prompt = load_prompt(
            agent_type="non_spy",
            version=1,
            player_roster="\n\nPLAYERS:\n- Player 0: Alice\n- Player 1: Bob\n",
            player_name="Alice",
            player_id=0,
            player_location="Bank",
            player_role="Teller",
        )

        assert "You are playing Spyfall as a NON-SPY" in prompt
        assert "LOCATION: Bank" in prompt
        assert "YOUR ROLE: Teller" in prompt
        assert "Alice" in prompt
        assert "Player 0" in prompt
        assert "Bob" in prompt
        assert "action_type" in prompt

    def test_load_spy_prompt_with_player_roster(self):
        """Load spy prompt with player roster included."""
        player_roster = "\n\nPLAYERS:\n- Player 0: Alice\n- Player 1: Bob\n- Player 2: Charlie\n"
        prompt = load_prompt(
            agent_type="spy",
            version=1,
            location_list="Bank, Airport",
            player_roster=player_roster,
            player_name="Alice",
            player_id=0,
        )

        assert "PLAYERS:" in prompt
        assert "Bob" in prompt
        assert "Charlie" in prompt

    def test_load_spy_prompt_without_player_roster(self):
        """Load spy prompt without player roster."""
        prompt = load_prompt(
            agent_type="spy",
            version=1,
            location_list="Bank, Airport",
            player_roster="",
            player_name="Alice",
            player_id=0,
        )

        # Should not have the PLAYERS section
        assert "PLAYERS:" not in prompt
        # But should still have the player's own identity
        assert "Alice" in prompt

    def test_invalid_agent_type_raises_error(self):
        """Loading invalid agent type should raise ValueError."""
        with pytest.raises(ValueError, match="Unknown agent type"):
            load_prompt(
                agent_type="invalid",
                version=1,
                player_name="Alice",
                player_id=0,
            )

    def test_invalid_version_raises_error(self):
        """Loading non-existent version should raise FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_prompt(
                agent_type="spy",
                version=999,
                location_list="Bank",
                player_roster="",
                player_name="Alice",
                player_id=0,
            )

    def test_missing_required_variable_raises_error(self):
        """Loading prompt without required variables should raise KeyError."""
        with pytest.raises(KeyError):
            load_prompt(
                agent_type="spy",
                version=1,
                # Missing required variables
            )

    def test_get_latest_version_spy(self):
        """Get latest version number for spy agent."""
        version = get_latest_version("spy")
        assert isinstance(version, int)
        assert version >= 1

    def test_get_latest_version_non_spy(self):
        """Get latest version number for non-spy agent."""
        version = get_latest_version("non_spy")
        assert isinstance(version, int)
        assert version >= 1

    def test_get_latest_version_invalid_agent(self):
        """Get latest version for invalid agent should raise ValueError."""
        with pytest.raises(ValueError, match="Unknown agent type"):
            get_latest_version("invalid")


class TestPromptContent:
    """Test that prompts contain expected content."""

    def test_spy_prompt_contains_strategy(self):
        """Spy prompt should contain strategy section."""
        prompt = load_prompt(
            agent_type="spy",
            version=1,
            location_list="Bank, Airport",
            player_roster="",
            player_name="Alice",
            player_id=0,
        )

        assert "STRATEGY:" in prompt
        assert "Listen carefully" in prompt
        assert "vague but plausible" in prompt

    def test_spy_prompt_contains_all_action_examples(self):
        """Spy prompt should contain all action type examples."""
        prompt = load_prompt(
            agent_type="spy",
            version=1,
            location_list="Bank",
            player_roster="",
            player_name="Alice",
            player_id=0,
        )

        # Check for all spy-specific actions
        assert "ask_question" in prompt
        assert "answer_question" in prompt
        assert "accuse" in prompt
        assert "vote" in prompt
        assert "spy_reveal" in prompt
        assert "spy_guess" in prompt
        assert "pass" in prompt

    def test_non_spy_prompt_contains_examples(self):
        """Non-spy prompt should contain good/bad question examples."""
        prompt = load_prompt(
            agent_type="non_spy",
            version=1,
            player_roster="",
            player_name="Alice",
            player_id=0,
            player_location="Bank",
            player_role="Teller",
        )

        assert "GOOD QUESTION EXAMPLES" in prompt
        assert "BAD QUESTION EXAMPLES" in prompt
        assert "dress code" in prompt

    def test_non_spy_prompt_does_not_contain_spy_actions(self):
        """Non-spy prompt should not contain spy-specific actions."""
        prompt = load_prompt(
            agent_type="non_spy",
            version=1,
            player_roster="",
            player_name="Alice",
            player_id=0,
            player_location="Bank",
            player_role="Teller",
        )

        # Non-spy should not have spy_reveal or spy_guess
        assert "spy_reveal" not in prompt
        assert "spy_guess" not in prompt
