"""Data models for Spyfall game."""
from dataclasses import dataclass
from enum import Enum
from typing import Optional


@dataclass
class Location:
    """A game location with associated roles."""
    name: str
    roles: list[str]


@dataclass
class Player:
    """A player in the game."""
    id: int
    name: str
    is_spy: bool
    role: Optional[str]
    location: Optional[str]
    has_accused_this_round: bool = False


@dataclass
class GameEvent:
    """An event that occurred during the game."""
    event_type: str
    action: str
    actor: Optional[int]
    target: Optional[int]
    content: str
    visibility: list[int]
    timestamp: float
    private_reasoning: Optional[str] = None


@dataclass
class Action:
    """An action taken by a player."""
    action_type: str
    target: Optional[int] = None
    content: Optional[str] = None
    private_reasoning: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of validating an action."""
    is_valid: bool
    error_message: Optional[str] = None


class GameState(Enum):
    """Phases of the game."""
    SETUP = "setup"
    QUESTIONING = "questioning"
    MID_VOTE = "mid_vote"
    ACCUSATION_PHASE = "accusation_phase"
    SPY_GUESS = "spy_guess"
    ROUND_END = "round_end"
