"""Tests for Game Loop (Step 13)."""

import pytest
from unittest.mock import Mock, call

from game import SpyfallGame
from models import Action, GameState, GameEvent
from agents.base import SpyfallAgent


class TestGameRunBasic:
    """13.1 run() executes full game."""

    def test_run_returns_events(self):
        """run() should return list of game events."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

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

        result = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert isinstance(result, list)
        assert len(result) > 0
        assert all(isinstance(e, GameEvent) for e in result)

    def test_run_completes_game(self):
        """run() should complete and set a winner."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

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

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.state == GameState.ROUND_END
        assert game.winner is not None

    def test_run_calls_setup(self):
        """run() should call setup() if not already set up."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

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

        assert game.state == GameState.SETUP

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert len(game.players) == 3

    def test_run_uses_spy_agent_for_spy(self):
        """run() should use spy_agent for the spy player."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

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

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Spy agent should have been called
        assert spy_agent.get_action.called
        # Check that spy agent was called with a spy player
        for call_args in spy_agent.get_action.call_args_list:
            player = call_args[0][0]
            assert player.is_spy

    def test_run_uses_non_spy_agent_for_non_spies(self):
        """run() should use non_spy_agent for non-spy players."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            # Non-spy accuses player 0 (the spy)
            if "accuse" in available_actions and not player.is_spy:
                return Action(action_type="accuse", target=0)
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            # Only guess when required (not during questioning where it's optional)
            if "spy_guess" in available_actions and "ask_question" not in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong guess
            if "ask_question" in available_actions:
                target = 0 if player.id != 0 else 1
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Non-spy agent should have been called
        assert non_spy_agent.get_action.called
        # Check that non-spy agent was only called with non-spy players
        for call_args in non_spy_agent.get_action.call_args_list:
            player = call_args[0][0]
            assert not player.is_spy


class TestGameRunValidationRetries:
    """13.2 run() handles validation failures."""

    def test_run_retries_on_invalid_action(self):
        """run() should retry when agent returns invalid action."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        spy_call_count = [0]

        def spy_action(player, messages, available_actions, context=None):
            spy_call_count[0] += 1
            if spy_call_count[0] == 1:
                # First call: invalid action (invalid location name)
                return Action(action_type="spy_guess", content="InvalidLocation")
            else:
                # Second call: valid action
                return Action(action_type="spy_guess", content="Bank")

        def non_spy_action(player, messages, available_actions, context=None):
            if "ask_question" in available_actions:
                return Action(action_type="ask_question", target=0, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = spy_action
        non_spy_agent.get_action.side_effect = non_spy_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Should have retried at least once
        assert spy_call_count[0] >= 2

    def test_run_adds_validation_error_event_on_failure(self):
        """run() should add validation_error event so agent can see what went wrong."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        spy_call_count = [0]

        def spy_action(player, messages, available_actions, context=None):
            spy_call_count[0] += 1
            if spy_call_count[0] == 1:
                # First call: invalid action (invalid location name)
                return Action(action_type="spy_guess", content="InvalidLocation")
            elif "spy_guess" in available_actions:
                # Valid guess
                return Action(action_type="spy_guess", content="Bank")
            return Action(action_type="pass")

        def non_spy_action(player, messages, available_actions, context=None):
            if "ask_question" in available_actions:
                return Action(action_type="ask_question", target=0, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = spy_action
        non_spy_agent.get_action.side_effect = non_spy_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Should have a validation_error event
        validation_errors = [e for e in game.events if e.action == "validation_error"]
        assert len(validation_errors) >= 1
        # Error should be private to the player who made the invalid action
        assert validation_errors[0].visibility == [0]  # spy is player 0

    def test_run_raises_after_3_failures_no_pass_available(self):
        """run() should raise RuntimeError after 3 validation failures when pass is not available."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        # Set up ACCUSATION_PHASE where current accuser must accuse (no pass)
        game.state = GameState.ACCUSATION_PHASE
        game.accusers_remaining = [0, 1, 2]
        game.current_accuser = 0  # Spy is first accuser

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        spy_call_count = [0]

        def spy_action(player, messages, available_actions, context=None):
            spy_call_count[0] += 1
            # Always return invalid accuse action - accusing self
            return Action(action_type="accuse", target=0)  # Can't accuse self

        spy_agent.get_action.side_effect = spy_action

        with pytest.raises(RuntimeError, match="failed to provide valid action"):
            game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Spy agent should have been called exactly 3 times
        assert spy_call_count[0] == 3

    def test_run_max_retries_is_3(self):
        """run() should retry exactly 3 times before raising RuntimeError."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        # Set up QUESTIONING where spy is questioner
        game.state = GameState.QUESTIONING
        game.current_questioner = 0  # Spy is current questioner
        game.players[0].has_accused_this_round = True  # Already accused

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        spy_call_count = [0]

        def spy_action(player, messages, available_actions, context=None):
            spy_call_count[0] += 1
            # Always return invalid action - asking self
            if "ask_question" in available_actions:
                return Action(action_type="ask_question", target=0, content="Q?")  # Can't ask self
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = spy_action

        with pytest.raises(RuntimeError, match="failed to provide valid action"):
            game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Should have exactly 3 validation errors for the spy's failed attempts
        validation_errors = [e for e in game.events if e.action == "validation_error" and e.visibility == [0]]
        assert len(validation_errors) == 3

    def test_run_raises_exception_when_no_valid_fallback(self):
        """run() should raise exception when validation fails and pass isn't available."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        # Manually set state to SPY_GUESS where pass isn't available
        game.state = GameState.SPY_GUESS

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def spy_action(player, messages, available_actions, context=None):
            # Always return invalid action - invalid location
            return Action(action_type="spy_guess", content="InvalidLocation")

        spy_agent.get_action.side_effect = spy_action

        with pytest.raises(RuntimeError, match="failed to provide valid action"):
            game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)


class TestGameRunSpyWins:
    """Test run() scenarios where spy wins."""

    def test_run_spy_wins_correct_guess(self):
        """Spy wins by guessing correctly."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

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

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.winner == "spy"

    def test_run_spy_wins_wrong_accusation(self):
        """Spy wins when non-spies accuse wrong person."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "accuse" in available_actions and not player.is_spy:
                # Accuse wrong person (player 2 is not the spy if spy is 0)
                target = 2 if player.id != 2 else 1
                return Action(action_type="accuse", target=target)
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            if "ask_question" in available_actions:
                target = 0 if player.id != 0 else 1
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.winner == "spy"


class TestGameRunNonSpiesWin:
    """Test run() scenarios where non-spies win."""

    def test_run_non_spies_win_catch_spy(self):
        """Non-spies win by catching the spy who guesses wrong."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "accuse" in available_actions and not player.is_spy:
                return Action(action_type="accuse", target=0)  # Correctly accuse spy
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong guess
            if "ask_question" in available_actions:
                target = 0 if player.id != 0 else 1
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.winner == "non-spies"

    def test_run_non_spies_win_spy_wrong_guess(self):
        """Non-spies win when spy guesses wrong location."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "spy_reveal" in available_actions:
                return Action(action_type="spy_reveal")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong!
            if "ask_question" in available_actions:
                target = 0 if player.id != 0 else 1
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.winner == "non-spies"
