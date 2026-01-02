"""Tests for state transitions (Step 7)."""

import pytest

from game import SpyfallGame
from models import Action, GameState


class TestSetupToQuestioning:
    """7.1 SETUP → QUESTIONING after setup()."""

    def test_state_is_setup_before_setup_called(self):
        """State should be SETUP initially."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        assert game.state == GameState.SETUP

    def test_state_is_questioning_after_setup(self):
        """State should be QUESTIONING after setup() is called."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        assert game.state == GameState.QUESTIONING


class TestQuestioningToMidVote:
    """7.2 QUESTIONING → MID_VOTE on accuse."""

    def test_accuse_triggers_mid_vote(self):
        """Accusing during questioning should transition to MID_VOTE."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        assert game.state == GameState.QUESTIONING

        action = Action(action_type="accuse", target=1)
        game.apply_action(0, action)

        assert game.state == GameState.MID_VOTE
        assert game.accused_player == 1

    def test_accuse_sets_accused_player(self):
        """Accuse should set the accused_player field."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        action = Action(action_type="accuse", target=3)
        game.apply_action(0, action)

        assert game.accused_player == 3


class TestMidVoteToQuestioning:
    """7.3 MID_VOTE → QUESTIONING on non-unanimous vote."""

    def test_non_unanimous_vote_returns_to_questioning(self):
        """Failed vote should return to QUESTIONING."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))
        assert game.state == GameState.MID_VOTE

        # Players 0, 2, 3, 4 vote (player 1 is accused, can't vote)
        # Not unanimous: 3 guilty, 1 not_guilty
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="not_guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        assert game.state == GameState.QUESTIONING

    def test_non_unanimous_clears_accused_player(self):
        """Failed vote should clear accused_player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        game.apply_action(2, Action(action_type="accuse", target=1))

        # Not unanimous
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        assert game.accused_player is None


class TestMidVoteToSpyGuess:
    """7.4 MID_VOTE → SPY_GUESS on unanimous guilty (spy accused)."""

    def test_unanimous_guilty_on_spy_goes_to_spy_guess(self):
        """Catching the spy unanimously should go to SPY_GUESS."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 0 (the spy)
        game.apply_action(2, Action(action_type="accuse", target=0))
        assert game.state == GameState.MID_VOTE

        # All non-accused vote guilty (players 1, 2, 3, 4)
        game.apply_action(1, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        assert game.state == GameState.SPY_GUESS


class TestMidVoteToRoundEnd:
    """7.5 MID_VOTE → ROUND_END on unanimous guilty (non-spy accused)."""

    def test_unanimous_guilty_on_non_spy_ends_round(self):
        """Wrongly accusing a non-spy unanimously ends round (spy wins)."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1 (not the spy)
        game.apply_action(2, Action(action_type="accuse", target=1))
        assert game.state == GameState.MID_VOTE

        # All non-accused vote guilty (players 0, 2, 3, 4)
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        assert game.state == GameState.ROUND_END

    def test_wrong_conviction_spy_wins(self):
        """Wrongly convicting a non-spy means spy wins."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        game.apply_action(2, Action(action_type="accuse", target=1))

        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        assert game.winner == "spy"


class TestQuestioningToAccusationPhase:
    """7.6 QUESTIONING → ACCUSATION_PHASE after N questions."""

    def test_question_limit_triggers_accusation_phase(self):
        """Reaching question limit should trigger ACCUSATION_PHASE."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.question_limit = 3  # Set low limit for testing

        # Simulate question/answer cycles
        game.current_questioner = 0
        for i in range(3):
            target = (game.current_questioner + 1) % 5
            game.apply_action(game.current_questioner, Action(action_type="ask_question", target=target, content="Q?"))
            game.apply_action(target, Action(action_type="answer_question", content="A"))

        assert game.state == GameState.ACCUSATION_PHASE

    def test_accusation_phase_sets_current_accuser(self):
        """ACCUSATION_PHASE should set current_accuser."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.question_limit = 1

        game.current_questioner = 0
        game.apply_action(0, Action(action_type="ask_question", target=1, content="Q?"))
        game.apply_action(1, Action(action_type="answer_question", content="A"))

        assert game.state == GameState.ACCUSATION_PHASE
        assert game.current_accuser is not None


class TestAccusationPhaseRotation:
    """7.7 ACCUSATION_PHASE rotation and exhaustion."""

    def test_accusers_rotate_left_on_pass(self):
        """Accusers should rotate left when they pass."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        game.apply_action(0, Action(action_type="pass"))

        assert game.current_accuser == 1
        assert 0 not in game.accusers_remaining

    def test_spy_wins_if_all_accusers_exhausted(self):
        """Spy wins if all accusers pass without conviction."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        # All players pass
        for player_id in range(5):
            game.apply_action(player_id, Action(action_type="pass"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

    def test_accusation_triggers_vote_in_accusation_phase(self):
        """Accusation during ACCUSATION_PHASE triggers vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        game.apply_action(0, Action(action_type="accuse", target=1))

        assert game.state == GameState.MID_VOTE
        assert game.accused_player == 1

    def test_failed_vote_in_accusation_phase_moves_to_next_accuser(self):
        """After failed vote in ACCUSATION_PHASE, should move to next accuser."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        # Player 0 accuses Player 1
        game.apply_action(0, Action(action_type="accuse", target=1))
        assert game.state == GameState.MID_VOTE

        # Non-unanimous vote (3 guilty, 1 not_guilty) - players 0, 2, 3, 4 vote
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="not_guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # Should return to ACCUSATION_PHASE with next accuser
        assert game.state == GameState.ACCUSATION_PHASE
        assert 0 not in game.accusers_remaining, "Player 0 should be removed from accusers_remaining"
        assert game.current_accuser == 1, "Current accuser should move to player 1"

    def test_failed_vote_in_accusation_phase_allows_next_accuser_to_act(self):
        """After failed vote, next accuser should have valid actions available."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        # Player 0 accuses Player 1
        game.apply_action(0, Action(action_type="accuse", target=1))

        # Non-unanimous vote
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # Player 1 (next accuser) should be able to accuse
        available = game.get_available_actions(1)
        assert "accuse" in available, "Next accuser should be able to accuse"


class TestSpyGuessToRoundEnd:
    """7.8 SPY_GUESS → ROUND_END."""

    def test_correct_guess_spy_wins(self):
        """Correct location guess means spy wins."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        game.apply_action(0, Action(action_type="spy_guess", content="Bank"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

    def test_wrong_guess_non_spies_win(self):
        """Wrong location guess means non-spies win."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        game.apply_action(0, Action(action_type="spy_guess", content="Casino"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "non-spies"


class TestSpyGuessVoluntary:
    """7.9 spy_guess during QUESTIONING or ACCUSATION_PHASE (voluntary guess)."""

    def test_spy_can_guess_during_questioning_correct(self):
        """Spy can guess during QUESTIONING and win if correct."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        assert game.state == GameState.QUESTIONING

        game.apply_action(0, Action(action_type="spy_guess", content="Bank"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

    def test_spy_can_guess_during_questioning_incorrect(self):
        """Spy can guess during QUESTIONING and lose if incorrect."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        assert game.state == GameState.QUESTIONING

        game.apply_action(0, Action(action_type="spy_guess", content="Casino"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "non-spies"

    def test_spy_can_guess_during_accusation_phase(self):
        """Spy can guess during ACCUSATION_PHASE."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.accusers_remaining = [1, 2, 3, 4]
        game.current_accuser = 1

        game.apply_action(0, Action(action_type="spy_guess", content="Bank"))

        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

    def test_spy_guess_not_allowed_during_mid_vote(self):
        """spy_guess should not be valid during MID_VOTE."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        result = game.validate_action(0, Action(action_type="spy_guess", content="Bank"))

        assert result.is_valid is False

    def test_only_spy_can_guess(self):
        """Only the spy can use spy_guess."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 1 is not the spy
        result = game.validate_action(1, Action(action_type="spy_guess", content="Bank"))

        assert result.is_valid is False

    def test_voluntary_guess_emits_reveal_event(self):
        """Voluntary spy_guess should emit a reveal event before the guess."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        initial_event_count = len(game.events)

        game.apply_action(0, Action(action_type="spy_guess", content="Bank"))

        # Should have 3 new events: spy_reveal, spy_guess, round_end
        assert len(game.events) == initial_event_count + 3
        reveal_event = game.events[-3]
        guess_event = game.events[-2]

        assert reveal_event.action == "spy_reveal"
        assert "spy" in reveal_event.content.lower()
        assert guess_event.action == "spy_guess"
        assert "Bank" in guess_event.content
