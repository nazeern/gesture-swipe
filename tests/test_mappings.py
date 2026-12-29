from gesture_swipe.control import actions
from gesture_swipe.control.mappings import lookup
from gesture_swipe.gestures import Gesture

CHROME = "com.google.Chrome"


def test_global_binding_applies_anywhere():
    assert lookup(Gesture.PALM_SWIPE_LEFT, "com.apple.Terminal", "") is actions.NEXT_SPACE


def test_youtube_binding_only_applies_on_youtube():
    gesture = Gesture.TWO_FINGER_SWIPE_RIGHT
    assert lookup(gesture, CHROME, "https://www.youtube.com/watch?v=x") is actions.YOUTUBE_FASTER
    assert lookup(gesture, CHROME, "https://example.com/?q=youtube.com") is None
    assert lookup(gesture, CHROME, "https://notyoutube.com") is None


def test_closing_pauses_and_opening_plays():
    assert lookup(Gesture.PALM_TO_FIST, CHROME, "") is actions.PAUSE
    assert lookup(Gesture.FIST_TO_PALM, CHROME, "") is actions.PLAY
