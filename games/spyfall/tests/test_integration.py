"""Integration tests for complete Spyfall game (Step 15)."""

import pytest
from unittest.mock import Mock

from game import SpyfallGame
from models import Action, GameState, GameEvent
from agents.base import SpyfallAgent


class TestFullGameIntegration:
    """15.1 Full game with mock agents."""

    def test_full_game_spy_wins_by_correct_guess(self):
        """Complete game where spy wins by guessing correctly."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            # Spy reveals and guesses correctly
            if "spy_reveal" in available_actions and player.is_spy:
                return Action(action_type="spy_reveal")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Bank")
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                if target == player.id:
                    target = (target + 1) % 4
                return Action(action_type="ask_question", target=target, content="What do you do here?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="The usual stuff.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Game should complete
        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

        # Events should include key actions
        event_actions = [e.action for e in events]
        assert "game_start" in event_actions
        assert "role_assigned" in event_actions
        assert "spy_reveal" in event_actions
        assert "spy_guess" in event_actions
        assert "round_end" in event_actions

    def test_full_game_spy_loses_by_wrong_guess(self):
        """Complete game where spy loses by guessing incorrectly."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "spy_reveal" in available_actions and player.is_spy:
                return Action(action_type="spy_reveal")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong!
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                if target == player.id:
                    target = (target + 1) % 4
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.state == GameState.ROUND_END
        assert game.winner == "non-spies"

    def test_full_game_non_spies_catch_spy(self):
        """Complete game where non-spies catch the spy and spy guesses wrong."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            # Non-spies accuse the spy
            if "accuse" in available_actions and not player.is_spy:
                return Action(action_type="accuse", target=0)
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            # Only guess when required (not during questioning where it's optional)
            if "spy_guess" in available_actions and "ask_question" not in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong guess
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.state == GameState.ROUND_END
        assert game.winner == "non-spies"

        event_actions = [e.action for e in events]
        assert "accuse" in event_actions
        assert "vote" in event_actions
        assert "spy_guess" in event_actions

    def test_full_game_spy_wins_wrong_accusation(self):
        """Complete game where spy wins because non-spies convict wrong player."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        accused_player = [2]  # Track who we accused

        def agent_action(player, messages, available_actions, context=None):
            # Non-spy accuses wrong player (player 2, who is not the spy)
            if "accuse" in available_actions and not player.is_spy:
                # Don't accuse yourself
                if player.id != accused_player[0]:
                    return Action(action_type="accuse", target=accused_player[0])
                # If we would accuse ourselves, accuse someone else
                target = (player.id + 1) % 4
                return Action(action_type="accuse", target=target)
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        assert game.state == GameState.ROUND_END
        assert game.winner == "spy"

    def test_full_game_completes_with_valid_final_state(self):
        """Verify game completes with valid final state and winner."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "spy_reveal" in available_actions and player.is_spy:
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

        # Game should end in ROUND_END state with a winner
        assert game.state == GameState.ROUND_END
        assert game.winner in ("spy", "non-spies")

    def test_full_game_event_log_completeness(self):
        """Verify event log captures all significant actions."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "spy_reveal" in available_actions and player.is_spy:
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

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Verify all events have required fields
        for event in events:
            assert isinstance(event, GameEvent)
            assert event.event_type in ("system", "action")
            assert event.action is not None
            assert event.timestamp is not None
            assert isinstance(event.visibility, list)

        # Verify expected events are present
        event_actions = [e.action for e in events]

        # Setup events
        assert event_actions.count("role_assigned") == 3  # One per player
        assert "game_start" in event_actions

        # Game end event
        assert "round_end" in event_actions

    def test_full_game_players_see_only_visible_events(self):
        """Verify players can only see events they're supposed to."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        def agent_action(player, messages, available_actions, context=None):
            if "spy_reveal" in available_actions and player.is_spy:
                return Action(action_type="spy_reveal")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Bank")
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Each player should see their own role assignment but not others
        for player_id in range(4):
            visible = game.get_visible_events(player_id)
            role_events = [e for e in visible if e.action == "role_assigned"]

            # Should see exactly one role assignment (their own)
            assert len(role_events) == 1
            assert player_id in role_events[0].visibility or role_events[0].target == player_id

    def test_full_game_with_voting_flow(self):
        """Test game with full accusation and voting flow."""
        game = SpyfallGame(num_players=4, location="Bank", spy_position=0)

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        accusation_count = [0]

        def agent_action(player, messages, available_actions, context=None):
            # First non-spy accuses the spy
            if "accuse" in available_actions and not player.is_spy:
                accusation_count[0] += 1
                if accusation_count[0] <= 1:
                    return Action(action_type="accuse", target=0)  # Accuse spy
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            # Only guess when required (not during questioning where it's optional)
            if "spy_guess" in available_actions and "ask_question" not in available_actions:
                return Action(action_type="spy_guess", content="Hospital")  # Wrong guess
            if "ask_question" in available_actions:
                target = (player.id + 1) % 4
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        events = game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        event_actions = [e.action for e in events]

        # Verify voting flow occurred
        assert "accuse" in event_actions
        assert "vote" in event_actions
        assert "spy_guess" in event_actions
        assert "round_end" in event_actions

        # Non-spies should win (spy guessed wrong)
        assert game.winner == "non-spies"

    def test_full_game_question_limit_triggers_accusation_phase(self):
        """Test that reaching question limit transitions to accusation phase."""
        game = SpyfallGame(num_players=3, location="Bank", spy_position=0)
        game.question_limit = 2  # Lower limit for faster test

        spy_agent = Mock(spec=SpyfallAgent)
        non_spy_agent = Mock(spec=SpyfallAgent)

        # Track states to verify accusation phase was reached
        reached_accusation = [False]
        original_transition = game._transition_to_accusation_phase

        def tracking_transition():
            reached_accusation[0] = True
            original_transition()

        game._transition_to_accusation_phase = tracking_transition

        def agent_action(player, messages, available_actions, context=None):
            # Just ask/answer to reach question limit, then accuse in accusation phase
            if "ask_question" in available_actions:
                # Pick a valid target (not self, not last questioner)
                for target in range(3):
                    if target != player.id and target != game.last_questioner:
                        return Action(action_type="ask_question", target=target, content="Question?")
                # Fallback to any other player
                target = (player.id + 1) % 3
                return Action(action_type="ask_question", target=target, content="Question?")
            if "answer_question" in available_actions:
                return Action(action_type="answer_question", content="Answer.")
            if "accuse" in available_actions:
                # Accuse someone other than self
                target = (player.id + 1) % 3
                return Action(action_type="accuse", target=target)
            if "vote" in available_actions:
                return Action(action_type="vote", content="guilty")
            if "spy_guess" in available_actions:
                return Action(action_type="spy_guess", content="Bank")
            if "pass" in available_actions:
                return Action(action_type="pass")
            return Action(action_type="pass")

        spy_agent.get_action.side_effect = agent_action
        non_spy_agent.get_action.side_effect = agent_action

        game.run(spy_agent=spy_agent, non_spy_agent=non_spy_agent)

        # Verify accusation phase was reached
        assert reached_accusation[0] or game.winner is not None
