"""Tests for apply_action (Step 9)."""

import pytest

from game import SpyfallGame
from models import Action, GameEvent, GameState


class TestApplyActionCreatesEvents:
    """9.1 apply_action creates correct event."""

    def test_ask_question_creates_event(self):
        """ask_question should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        initial_event_count = len(game.events)
        action = Action(action_type="ask_question", target=1, content="Where were you?")
        game.apply_action(0, action)

        # New event should be created
        assert len(game.events) == initial_event_count + 1
        event = game.events[-1]

        assert isinstance(event, GameEvent)
        assert event.event_type == "action"
        assert event.action == "ask_question"
        assert event.actor == 0
        assert event.target == 1
        assert "Where were you?" in event.content
        assert event.visibility == []  # Public event

    def test_answer_question_creates_event(self):
        """answer_question should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 1

        initial_event_count = len(game.events)
        action = Action(action_type="answer_question", content="I was counting money.")
        game.apply_action(1, action)

        assert len(game.events) == initial_event_count + 1
        event = game.events[-1]

        assert event.event_type == "action"
        assert event.action == "answer_question"
        assert event.actor == 1
        assert "I was counting money." in event.content
        assert event.visibility == []

    def test_accuse_creates_event(self):
        """accuse should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        initial_event_count = len(game.events)
        action = Action(action_type="accuse", target=2)
        game.apply_action(0, action)

        # Accusation now creates 2 events: the accuse event and the accuser's automatic guilty vote
        assert len(game.events) == initial_event_count + 2
        accuse_event = game.events[-2]
        vote_event = game.events[-1]

        # Check accuse event
        assert accuse_event.event_type == "action"
        assert accuse_event.action == "accuse"
        assert accuse_event.actor == 0
        assert accuse_event.target == 2
        assert "spy" in accuse_event.content.lower()
        assert accuse_event.visibility == []

        # Check automatic vote event
        assert vote_event.event_type == "action"
        assert vote_event.action == "vote"
        assert vote_event.actor == 0
        assert vote_event.target is None
        assert "guilty" in vote_event.content.lower()

    def test_vote_creates_event(self):
        """vote should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1

        initial_event_count = len(game.events)
        action = Action(action_type="vote", content="guilty")
        game.apply_action(0, action)

        assert len(game.events) == initial_event_count + 1
        event = game.events[-1]

        assert event.event_type == "action"
        assert event.action == "vote"
        assert event.actor == 0
        assert "guilty" in event.content
        assert event.visibility == []

    def test_spy_guess_creates_event(self):
        """spy_guess should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        initial_event_count = len(game.events)
        action = Action(action_type="spy_guess", content="Casino")
        game.apply_action(0, action)

        # spy_guess creates 2 events: spy_guess and round_end
        assert len(game.events) == initial_event_count + 2
        spy_guess_event = game.events[-2]
        round_end_event = game.events[-1]

        # Check spy_guess event
        assert spy_guess_event.event_type == "action"
        assert spy_guess_event.action == "spy_guess"
        assert spy_guess_event.actor == 0
        assert "Casino" in spy_guess_event.content
        assert spy_guess_event.visibility == []

        # Check round_end event
        assert round_end_event.event_type == "system"
        assert round_end_event.action == "round_end"
        assert round_end_event.visibility == []

    def test_spy_guess_voluntary_creates_reveal_and_guess_events(self):
        """spy_guess during QUESTIONING should create reveal, guess, and round_end events."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        initial_event_count = len(game.events)
        action = Action(action_type="spy_guess", content="Bank")
        game.apply_action(0, action)

        # 3 events: spy_reveal, spy_guess, round_end
        assert len(game.events) == initial_event_count + 3
        reveal_event = game.events[-3]
        guess_event = game.events[-2]

        assert reveal_event.event_type == "action"
        assert reveal_event.action == "spy_reveal"
        assert reveal_event.actor == 0
        assert "spy" in reveal_event.content.lower()
        assert reveal_event.visibility == []

        assert guess_event.action == "spy_guess"
        assert "Bank" in guess_event.content

    def test_pass_creates_event(self):
        """pass should create a GameEvent with correct fields."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 0
        game.accusers_remaining = [0, 1, 2, 3, 4]

        initial_event_count = len(game.events)
        action = Action(action_type="pass")
        game.apply_action(0, action)

        assert len(game.events) == initial_event_count + 1
        event = game.events[-1]

        assert event.event_type == "action"
        assert event.action == "pass"
        assert event.actor == 0
        assert event.visibility == []

    def test_events_have_timestamps(self):
        """All events should have timestamps."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0

        action = Action(action_type="ask_question", target=1, content="Question?")
        game.apply_action(0, action)

        event = game.events[-1]
        assert event.timestamp > 0


class TestApplyActionUpdatesState:
    """9.2 apply_action updates game state."""

    def test_ask_question_sets_current_target(self):
        """ask_question should set current_target."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = None

        action = Action(action_type="ask_question", target=3, content="Question?")
        game.apply_action(0, action)

        assert game.current_target == 3

    def test_ask_question_sets_last_questioner(self):
        """ask_question should set last_questioner."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 2
        game.last_questioner = None

        action = Action(action_type="ask_question", target=3, content="Question?")
        game.apply_action(2, action)

        assert game.last_questioner == 2

    def test_answer_question_updates_current_questioner(self):
        """answer_question should set current_questioner to the answerer."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 3

        action = Action(action_type="answer_question", content="My answer")
        game.apply_action(3, action)

        assert game.current_questioner == 3

    def test_answer_question_clears_current_target(self):
        """answer_question should clear current_target."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 3

        action = Action(action_type="answer_question", content="My answer")
        game.apply_action(3, action)

        assert game.current_target is None

    def test_answer_question_increments_question_count(self):
        """answer_question should increment question_count."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.current_questioner = 0
        game.current_target = 1
        game.question_count = 5

        action = Action(action_type="answer_question", content="Answer")
        game.apply_action(1, action)

        assert game.question_count == 6

    def test_accuse_sets_accused_player(self):
        """accuse should set accused_player."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        action = Action(action_type="accuse", target=2)
        game.apply_action(0, action)

        assert game.accused_player == 2

    def test_accuse_sets_has_accused_this_round(self):
        """accuse should set has_accused_this_round for the accuser."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()

        assert game.players[0].has_accused_this_round is False

        action = Action(action_type="accuse", target=2)
        game.apply_action(0, action)

        assert game.players[0].has_accused_this_round is True

    def test_accuse_clears_votes(self):
        """accuse should clear the votes dict and add accuser's automatic guilty vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.votes = {0: "guilty", 1: "not_guilty"}  # Previous votes

        action = Action(action_type="accuse", target=2)
        game.apply_action(0, action)

        # Previous votes should be cleared, but accuser's vote should be present
        assert game.votes == {0: "guilty"}

    def test_vote_adds_to_votes_dict(self):
        """vote should add the player's vote to votes dict."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1
        game.votes = {}

        action = Action(action_type="vote", content="guilty")
        game.apply_action(0, action)

        assert game.votes[0] == "guilty"

    def test_vote_multiple_players(self):
        """Multiple players can vote."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.MID_VOTE
        game.accused_player = 1
        game.votes = {}

        game.apply_action(0, Action(action_type="vote", content="guilty"))
        game.apply_action(2, Action(action_type="vote", content="not_guilty"))

        assert game.votes[0] == "guilty"
        assert game.votes[2] == "not_guilty"

    def test_pass_removes_from_accusers_remaining(self):
        """pass should remove player from accusers_remaining."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        action = Action(action_type="pass")
        game.apply_action(2, action)

        assert 2 not in game.accusers_remaining

    def test_pass_updates_current_accuser(self):
        """pass should update current_accuser to next in list."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.ACCUSATION_PHASE
        game.current_accuser = 2
        game.accusers_remaining = [2, 3, 4]

        action = Action(action_type="pass")
        game.apply_action(2, action)

        assert game.current_accuser == 3

    def test_spy_guess_voluntary_transitions_to_round_end(self):
        """spy_guess during QUESTIONING should transition directly to ROUND_END."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        assert game.state == GameState.QUESTIONING

        action = Action(action_type="spy_guess", content="Bank")
        game.apply_action(0, action)

        assert game.state == GameState.ROUND_END

    def test_spy_guess_sets_winner_on_correct(self):
        """Correct spy_guess should set winner to 'spy'."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        action = Action(action_type="spy_guess", content="Bank")
        game.apply_action(0, action)

        assert game.winner == "spy"

    def test_spy_guess_sets_winner_on_incorrect(self):
        """Incorrect spy_guess should set winner to 'non-spies'."""
        game = SpyfallGame(num_players=5, location="Bank", spy_position=0)
        game.setup()
        game.state = GameState.SPY_GUESS

        action = Action(action_type="spy_guess", content="Casino")
        game.apply_action(0, action)

        assert game.winner == "non-spies"
