"""The vocabulary shared by detection and control."""

from dataclasses import dataclass
from enum import Enum, auto


class Pose(Enum):
    """Hand shapes."""

    OPEN_PALM = auto()
    TWO_FINGERS = auto()
    FIST = auto()
    OTHER = auto()


class Gesture(Enum):
    """Things that can be mapped to an action. Directions are from your point of view."""

    PALM_SWIPE_LEFT = auto()
    PALM_SWIPE_RIGHT = auto()
    PALM_TO_FIST = auto()
    FIST_TO_PALM = auto()
    TWO_FINGER_SWIPE_LEFT = auto()
    TWO_FINGER_SWIPE_RIGHT = auto()


@dataclass(frozen=True)
class Hand:
    """One observation of a hand. x and y are fractions of the frame, t is in seconds."""

    t: float
    x: float
    y: float
    pose: Pose
