"""Runs the action for a gesture, or just describes it in dry run."""

from ..gestures import Gesture
from . import macos
from .mappings import lookup


def dispatch(gesture: Gesture, live: bool) -> str:
    """Returns a message describing what happened. Failures don't stop the app."""
    name = gesture.name.lower().replace("_", " ")
    try:
        app = macos.front_app()
        action = lookup(gesture, app, macos.browser_url(app))
        if action is None:
            return f"{name}: nothing mapped here"
        if not live:
            return f"{name}: would run {action.name}"
        action.run()
        return f"{name}: {action.name}"
    except Exception as error:
        return f"{name}: failed ({error})"
