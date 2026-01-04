"""Test voting improvements: automatic accuser vote and parallel voting."""

import pytest
from games.spyfall.game import SpyfallGame, GameState
from games.spyfall.models import Action


class TestAccuserAutoVote:
    """Test that accuser automatically votes guilty."""

    def test_accuser_votes_guilty_automatically(self):
        """
        When a player makes an accusation, they should automatically vote guilty.
        The accuser should NOT be prompted to vote.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))

        assert game.state == GameState.MID_VOTE
        assert game.accused_player == 1
        assert game.accuser_for_current_vote == 2

        # CRITICAL: Accuser's vote should already be recorded as "guilty"
        assert 2 in game.votes, "Accuser should have already voted"
        assert game.votes[2] == "guilty", "Accuser's vote should be guilty"

    def test_accuser_cannot_vote_again(self):
        """
        After accuser has automatically voted, they should not be able to vote again.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))

        # Accuser's vote should already be recorded
        assert 2 in game.votes

        # Accuser should NOT have "vote" in their available actions
        accuser_actions = game.get_available_actions(2)
        assert "vote" not in accuser_actions, "Accuser should not be able to vote again"

    def test_only_non_accuser_non_accused_players_vote(self):
        """
        After accusation, only non-accuser and non-accused players should need to vote.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))

        # Expected voters: 0, 3, 4 (not player 1 who is accused, not player 2 who is accuser)
        # Player 0 should have vote action
        assert "vote" in game.get_available_actions(0)

        # Player 1 (accused) should NOT have vote action
        assert "vote" not in game.get_available_actions(1)

        # Player 2 (accuser) should NOT have vote action (already voted)
        assert "vote" not in game.get_available_actions(2)

        # Players 3 and 4 should have vote action
        assert "vote" in game.get_available_actions(3)
        assert "vote" in game.get_available_actions(4)


class TestParallelVoting:
    """Test that all eligible voters vote in parallel."""

    def test_all_eligible_voters_returned_by_get_next_actor(self):
        """
        After an accusation, _get_next_actor() should return ALL eligible voters
        (those who haven't voted yet, excluding accused and accuser).
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))

        # Accuser (2) has already voted automatically
        assert 2 in game.votes

        # Get next actors - should return ALL eligible voters
        next_actors = game._get_next_actor()

        # Should return a list/set of player IDs, not just one
        assert isinstance(next_actors, (list, set)), "_get_next_actor should return multiple players for parallel voting"

        # Expected voters: 0, 3, 4 (not 1 who is accused, not 2 who already voted)
        expected_voters = {0, 3, 4}
        assert set(next_actors) == expected_voters, f"Expected voters {expected_voters}, got {set(next_actors)}"

    def test_game_loop_collects_all_votes_in_parallel(self):
        """
        The game loop should collect votes from all eligible voters at once,
        not sequentially one by one.
        """
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        # Player 2 accuses player 1
        game.apply_action(2, Action(action_type="accuse", target=1))

        # At this point, only accuser has voted
        assert len(game.votes) == 1
        assert game.votes[2] == "guilty"

        # All eligible voters (0, 3, 4) should be able to vote simultaneously
        # This means we can apply all their votes before the game processes them
        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(3, Action(action_type="vote", content="guilty"))
        game.apply_action(4, Action(action_type="vote", content="guilty"))

        # After all votes are in, the vote should be resolved
        # (This test verifies that the game doesn't try to resolve after each individual vote)
        assert game.state != GameState.MID_VOTE, "Vote should be resolved after all votes are in"
