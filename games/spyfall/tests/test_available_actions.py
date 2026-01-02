"""Tests for available actions (Step 8)."""

import pytest

from game import SpyfallGame
from models import Action, GameState


class TestAvailableActionsQuestioning:
    """8.1 get_available_actions in QUESTIONING state."""

    def test_questioner_can_ask_question(self):
        """Current questioner should be able to ask questions."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = None

        actions = game.get_available_actions(2)

        assert "ask_question" in actions

    def test_questioner_can_accuse(self):
        """Current questioner should be able to accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = None

        actions = game.get_available_actions(2)

        assert "accuse" in actions

    def test_target_can_answer(self):
        """Current target should be able to answer."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = 3

        actions = game.get_available_actions(3)

        assert "answer_question" in actions

    def test_target_can_accuse(self):
        """Current target should also be able to accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = 3

        actions = game.get_available_actions(3)

        assert "accuse" in actions

    def test_spy_can_guess_during_questioning(self):
        """Spy should be able to guess during questioning."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = None

        # Player 0 is the spy
        actions = game.get_available_actions(0)

        assert "spy_guess" in actions

    def test_non_spy_cannot_guess(self):
        """Non-spy should not be able to guess."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = None

        # Player 1 is not the spy
        actions = game.get_available_actions(1)

        assert "spy_guess" not in actions

    def test_other_player_can_accuse(self):
        """Other players (not questioner or target) can accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = 3

        # Player 1 is neither questioner nor target
        actions = game.get_available_actions(1)

        assert "accuse" in actions

    def test_player_who_accused_cannot_accuse_again(self):
        """Player who already accused this round cannot accuse again."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.players[1].has_accused_this_round = True

        actions = game.get_available_actions(1)

        assert "accuse" not in actions

    def test_other_player_cannot_ask_or_answer(self):
        """Other players should not be able to ask or answer."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.current_target = 3

        # Player 1 is neither questioner nor target
        actions = game.get_available_actions(1)

        assert "ask_question" not in actions
        assert "answer_question" not in actions


class TestAvailableActionsMidVote:
    """8.2 get_available_actions in MID_VOTE state."""

    def test_non_accused_can_vote(self):
        """Non-accused players should be able to vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        # Player 0 is not accused
        actions = game.get_available_actions(0)

        assert "vote" in actions

    def test_accused_cannot_vote(self):
        """Accused player should not be able to vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        actions = game.get_available_actions(1)

        assert "vote" not in actions

    def test_player_who_voted_cannot_vote_again(self):
        """Player who already voted cannot vote again."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1
        game.votes = {0: "guilty"}  # Player 0 already voted

        actions = game.get_available_actions(0)

        assert "vote" not in actions

    def test_no_other_actions_during_vote(self):
        """Only voting should be available during MID_VOTE."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        actions = game.get_available_actions(0)

        assert "ask_question" not in actions
        assert "accuse" not in actions


class TestAvailableActionsAccusationPhase:
    """8.3 get_available_actions in ACCUSATION_PHASE state."""

    def test_current_accuser_can_accuse(self):
        """Current accuser should be able to accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        actions = game.get_available_actions(2)

        assert "accuse" in actions

    def test_current_accuser_cannot_pass(self):
        """Current accuser should not be able to pass - accusation is required."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        actions = game.get_available_actions(2)

        assert "pass" not in actions
        assert "accuse" in actions

    def test_non_current_accuser_cannot_accuse(self):
        """Non-current accuser should not be able to accuse."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        actions = game.get_available_actions(3)

        assert "accuse" not in actions

    def test_spy_can_guess_during_accusation_phase(self):
        """Spy should be able to guess during accusation phase."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        # Player 0 is the spy
        actions = game.get_available_actions(0)

        assert "spy_guess" in actions


class TestAvailableActionsSpyGuess:
    """8.4 get_available_actions in SPY_GUESS state."""

    def test_spy_can_guess(self):
        """Spy should be able to guess location."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        # Player 0 is the spy
        actions = game.get_available_actions(0)

        assert "spy_guess" in actions

    def test_non_spy_cannot_guess(self):
        """Non-spy should not have any actions during SPY_GUESS."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        # Player 1 is not the spy
        actions = game.get_available_actions(1)

        assert "spy_guess" not in actions
        assert len(actions) == 0

    def test_spy_only_has_guess_action(self):
        """Spy should only have spy_guess action in SPY_GUESS state."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        actions = game.get_available_actions(0)

        assert actions == ["spy_guess"]


class TestAvailableActionsRoundEnd:
    """Additional tests for ROUND_END state."""

    def test_no_actions_at_round_end(self):
        """No actions should be available at ROUND_END."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ROUND_END
        game.winner = "spy"

        actions = game.get_available_actions(0)

        assert len(actions) == 0
