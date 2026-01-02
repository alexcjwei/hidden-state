"""Tests for action validation (Step 6)."""

import pytest

from game import SpyfallGame
from models import Action, GameState, ValidationResult


class TestValidateAskQuestion:
    """6.1-6.2 validate ask_question tests."""

    def test_ask_question_valid_target_succeeds(self):
        """Asking a valid target should succeed."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        # Player 0 is the current questioner (set it explicitly for test)
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=1, content="Where were you?")
        result = game.validate_action(0, action)

        assert result.is_valid is True
        assert result.error_message is None

    def test_ask_question_cannot_ask_self(self):
        """Cannot ask yourself a question."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=0, content="Question?")
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert result.error_message is not None

    def test_ask_question_cannot_ask_previous_questioner(self):
        """Cannot ask the player who just asked you."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 1
        game.last_questioner = 0  # Player 0 just asked player 1

        action = Action(action_type="ask_question", target=0, content="Question?")
        result = game.validate_action(1, action)

        assert result.is_valid is False
        assert "previous" in result.error_message.lower() or "just asked" in result.error_message.lower()

    def test_ask_question_only_current_questioner_can_ask(self):
        """Only the current questioner can ask a question."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        # Player 1 tries to ask (not the questioner)
        action = Action(action_type="ask_question", target=2, content="Question?")
        result = game.validate_action(1, action)

        assert result.is_valid is False

    def test_ask_question_invalid_target(self):
        """Cannot ask a non-existent player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=99, content="Question?")
        result = game.validate_action(0, action)

        assert result.is_valid is False

    def test_ask_question_null_target_fails(self):
        """Cannot ask with null target."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=None, content="Question?")
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert result.error_message is not None

    def test_ask_question_null_content_fails(self):
        """Cannot ask with null content."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=1, content=None)
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert result.error_message is not None


class TestValidateAnswerQuestion:
    """6.3 validate answer_question tests."""

    def test_answer_question_target_can_answer(self):
        """The questioned player can answer."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 1  # Player 1 was asked

        action = Action(action_type="answer_question", content="My answer")
        result = game.validate_action(1, action)

        assert result.is_valid is True

    def test_answer_question_non_target_cannot_answer(self):
        """Non-target players cannot answer."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 1  # Player 1 was asked

        # Player 2 tries to answer
        action = Action(action_type="answer_question", content="My answer")
        result = game.validate_action(2, action)

        assert result.is_valid is False


class TestValidateAccuse:
    """6.4-6.5 validate accuse tests."""

    def test_accuse_cannot_self_accuse(self):
        """Cannot accuse yourself."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        action = Action(action_type="accuse", target=0)
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert "self" in result.error_message.lower() or "yourself" in result.error_message.lower()

    def test_accuse_valid_target_succeeds(self):
        """Accusing a valid target should succeed."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        action = Action(action_type="accuse", target=1)
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_accuse_cannot_accuse_twice_in_questioning(self):
        """Player who already accused cannot accuse again during questioning."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.players[0].has_accused_this_round = True

        action = Action(action_type="accuse", target=1)
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert "already" in result.error_message.lower() or "once" in result.error_message.lower()

    def test_accuse_invalid_target(self):
        """Cannot accuse non-existent player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        action = Action(action_type="accuse", target=99)
        result = game.validate_action(0, action)

        assert result.is_valid is False


class TestValidateSpyGuess:
    """6.6-6.7 validate spy_guess tests."""

    def test_spy_guess_valid_location_succeeds(self):
        """Spy guessing a valid location should succeed."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        action = Action(action_type="spy_guess", content="Casino")
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_spy_guess_invalid_location_fails(self):
        """Guessing an invalid location should fail."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        action = Action(action_type="spy_guess", content="Fake Location")
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert "location" in result.error_message.lower()

    def test_spy_guess_only_spy_can_guess(self):
        """Non-spy cannot use spy_guess."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        # Player 1 is not the spy
        action = Action(action_type="spy_guess", content="Casino")
        result = game.validate_action(1, action)

        assert result.is_valid is False
        assert "spy" in result.error_message.lower()


class TestValidateVote:
    """6.8 validate vote tests."""

    def test_vote_accused_cannot_vote(self):
        """The accused player cannot vote on themselves."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1  # Player 1 is accused

        action = Action(action_type="vote", content="guilty")
        result = game.validate_action(1, action)

        assert result.is_valid is False
        assert "accused" in result.error_message.lower()

    def test_vote_non_accused_can_vote(self):
        """Non-accused players can vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1  # Player 1 is accused

        action = Action(action_type="vote", content="guilty")
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_vote_valid_options(self):
        """Vote must be 'guilty' or 'not_guilty'."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        # Valid votes
        action1 = Action(action_type="vote", content="guilty")
        assert game.validate_action(0, action1).is_valid is True

        action2 = Action(action_type="vote", content="not_guilty")
        assert game.validate_action(0, action2).is_valid is True

        # Invalid vote
        action3 = Action(action_type="vote", content="maybe")
        assert game.validate_action(0, action3).is_valid is False


class TestValidatePass:
    """6.9 validate pass tests."""

    def test_pass_allowed_for_optional_accuse(self):
        """Pass should work for optional mid-round accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.QUESTIONING

        action = Action(action_type="pass")
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_pass_not_allowed_for_required_vote(self):
        """Pass should not work for required actions like voting."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        action = Action(action_type="pass")
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert "required" in result.error_message.lower() or "must" in result.error_message.lower()

    def test_pass_not_allowed_for_spy_guess(self):
        """Pass should not work during SPY_GUESS phase."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        action = Action(action_type="pass")
        result = game.validate_action(0, action)

        assert result.is_valid is False

    def test_pass_not_allowed_during_accusation_phase(self):
        """Pass should not work during ACCUSATION_PHASE - accusation is required."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2]

        action = Action(action_type="pass")
        result = game.validate_action(0, action)

        assert result.is_valid is False
        assert "required" in result.error_message.lower() or "must" in result.error_message.lower()


class TestValidateSpyGuessVoluntary:
    """Tests for spy_guess validation during voluntary guess (QUESTIONING/ACCUSATION_PHASE)."""

    def test_spy_guess_valid_in_questioning(self):
        """Spy can guess during QUESTIONING phase."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.QUESTIONING

        action = Action(action_type="spy_guess", content="Bank")
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_spy_guess_valid_in_accusation_phase(self):
        """Spy can guess during ACCUSATION_PHASE."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.accusers_remaining = [0, 1, 2]
        game.current_accuser = 1

        action = Action(action_type="spy_guess", content="Bank")
        result = game.validate_action(0, action)

        assert result.is_valid is True

    def test_spy_guess_only_spy_can_guess(self):
        """Non-spy cannot guess."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.QUESTIONING

        action = Action(action_type="spy_guess", content="Bank")
        result = game.validate_action(1, action)  # Player 1 is not spy

        assert result.is_valid is False
        assert "spy" in result.error_message.lower()
