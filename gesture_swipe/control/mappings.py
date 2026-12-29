"""Which gesture does what, and where. This is the file to edit."""

from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import urlparse

from ..gestures import Gesture
from . import actions
from .actions import Action

# Like a trackpad: swiping left brings in the space on the right.
GLOBAL = {
    Gesture.PALM_SWIPE_LEFT: actions.NEXT_SPACE,
    Gesture.PALM_SWIPE_RIGHT: actions.PREVIOUS_SPACE,
    Gesture.PALM_TO_FIST: actions.PAUSE,
    Gesture.FIST_TO_PALM: actions.PLAY,
}


@dataclass(frozen=True)
class Context:
    """Extra or overriding bindings that apply when matches(app, url) is true."""

    name: str
    matches: Callable[[str, str], bool]
    bindings: dict[Gesture, Action]


def is_youtube(app: str, url: str) -> bool:
    host = urlparse(url).hostname or ""
    return host == "youtube.com" or host.endswith(".youtube.com")


CONTEXTS = [
    Context(
        "YouTube",
        is_youtube,
        {
            Gesture.TWO_FINGER_SWIPE_RIGHT: actions.YOUTUBE_FASTER,
            Gesture.TWO_FINGER_SWIPE_LEFT: actions.YOUTUBE_SLOWER,
        },
    ),
]


def lookup(gesture: Gesture, app: str, url: str) -> Action | None:
    for context in CONTEXTS:
        if gesture in context.bindings and context.matches(app, url):
            return context.bindings[gesture]
    return GLOBAL.get(gesture)
