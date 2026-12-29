"""Named things the computer can do. Add new ones here."""

from collections.abc import Callable
from dataclasses import dataclass

from . import macos


@dataclass(frozen=True)
class Action:
    name: str
    run: Callable[[], None]


# Key codes: 123 left arrow, 124 right arrow, 43 comma, 47 period
NEXT_SPACE = Action("next space", lambda: macos.press(124, "control"))
PREVIOUS_SPACE = Action("previous space", lambda: macos.press(123, "control"))
PLAY = Action("play", macos.play)
PAUSE = Action("pause", macos.pause)
YOUTUBE_FASTER = Action("YouTube faster", lambda: macos.press(47, "shift"))
YOUTUBE_SLOWER = Action("YouTube slower", lambda: macos.press(43, "shift"))
