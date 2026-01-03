"""Test that questioning state is properly cleaned up after a failed accusation vote."""

import pytest
from games.spyfall.game import SpyfallGame, GameState
from games.spyfall.models import Action


class TestStateCleanupAfterFailedVote:
    """Test that game state is properly reset after failed accusation."""

    def test_floor_transfers_to_target_when_target_accused(self):
        """
        When someone waiting to answer (current_target) is accused and vote fails,
        they should get the floor (as they would have after answering).
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Current questioner asks player 1 (Bob)
        game.apply_action(game.current_questioner, Action(action_type="ask_question", target=1, content="Q1?"))

        # At this point: current_target=1 (Bob waiting to answer)
        assert game.current_target == 1

        # Before Bob answers, someone accuses Bob!
        game.apply_action(2, Action(action_type="accuse", target=1))
        assert game.accused_player == 1

        # Vote fails (not unanimous) - Bob is acquitted
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # After failed vote:
        assert game.state == GameState.QUESTIONING
        assert game.current_target is None, "current_target should be cleared (question abandoned)"
        assert game.accused_player is None, "accused_player cleared (acquitted)"

        # Bob (player 1) should get the floor since he was current_target
        assert game.current_questioner == 1, "Bob should get the floor (would have gotten it after answering)"

        # Next actor should be Bob
        next_actor = game._get_next_actor()
        assert next_actor == 1

        # Bob should be able to ask questions
        bob_actions = game.get_available_actions(1)
        assert "ask_question" in bob_actions, "Bob should be able to ask questions"

    def test_current_questioner_transferred_when_accused(self):
        """
        When the current_questioner is accused and vote fails,
        questioning should pass to the next player.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 0 asks player 1, player 1 answers
        game.apply_action(0, Action(action_type="ask_question", target=1, content="Q1?"))
        game.apply_action(1, Action(action_type="answer_question", content="A1"))

        # Now player 1 is the current_questioner
        assert game.current_questioner == 1
        assert game.current_target is None

        # Player 2 accuses player 1 (the current questioner!)
        game.apply_action(2, Action(action_type="accuse", target=1))

        # Vote fails
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # After failed vote:
        assert game.state == GameState.QUESTIONING
        assert game.current_target is None
        # current_questioner should pass to next player (player 2)
        assert game.current_questioner == 2, "Questioning should pass to next player when questioner is accused"
        assert game.accused_player is None

        # Player 2 should be able to ask questions
        player_2_actions = game.get_available_actions(2)
        assert "ask_question" in player_2_actions

    def test_floor_transfers_to_target_when_questioner_accuses_target(self):
        """
        When current_questioner accuses the current_target and vote fails,
        floor should transfer to current_target (as it would after answering).
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Get initial questioner
        initial_questioner = game.current_questioner

        # Current questioner asks player 1
        game.apply_action(initial_questioner, Action(action_type="ask_question", target=1, content="Q1?"))
        assert game.current_target == 1

        # Before player 1 answers, the questioner accuses player 1!
        game.apply_action(initial_questioner, Action(action_type="accuse", target=1))

        # Vote fails
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # After failed vote:
        assert game.state == GameState.QUESTIONING
        assert game.current_target is None, "current_target should be cleared"

        # Floor should transfer to player 1 (the target)
        assert game.current_questioner == 1, "Floor should transfer to the target (player 1)"

        # Player 1 should be able to ask questions
        player_1_actions = game.get_available_actions(1)
        assert "ask_question" in player_1_actions

    def test_current_target_cleared_in_accusation_phase_return(self):
        """
        When returning to ACCUSATION_PHASE after a failed vote,
        current_target should still be cleared.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Set up a pending question
        game.apply_action(0, Action(action_type="ask_question", target=1, content="Q1?"))
        assert game.current_target == 1

        # Manually transition to ACCUSATION_PHASE
        game.state = GameState.ACCUSATION_PHASE
        game.accusers_remaining = [0, 1, 2, 3, 4]
        game.current_accuser = 0

        # Player 0 accuses player 3
        game.apply_action(0, Action(action_type="accuse", target=3))

        # Vote fails
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(1, Action(action_type="vote", content="not_guilty"))
        game.apply_action(2, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # After failed vote, should return to ACCUSATION_PHASE
        assert game.state == GameState.ACCUSATION_PHASE
        assert game.current_accuser == 1  # Next accuser

        # current_target should be cleared
        assert game.current_target is None, "current_target should be cleared"

    def test_accused_player_not_forced_to_answer(self):
        """
        Regression test: accused player should not be forced to answer
        a question after being accused and vote failing.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Get initial questioner
        initial_questioner = game.current_questioner

        # Current questioner asks player 1 (Bob)
        game.apply_action(initial_questioner, Action(action_type="ask_question", target=1, content="Q1?"))

        # Player 2 accuses Bob before he can answer
        game.apply_action(2, Action(action_type="accuse", target=1))

        # Vote fails
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # Bob should NOT be forced to answer
        bob_actions = game.get_available_actions(1)
        assert "answer_question" not in bob_actions, "Bob should not be forced to answer after being accused"

        # Bob should be able to accuse (hasn't accused yet) and ask_question (has the floor)
        assert "accuse" in bob_actions
        assert "ask_question" in bob_actions, "Bob should have the floor to ask questions"

        # Next actor should be Bob (he gets the floor since he was current_target)
        next_actor = game._get_next_actor()
        assert next_actor == 1, "Next actor should be Bob (he was current_target)"
