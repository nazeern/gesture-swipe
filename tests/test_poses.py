import numpy as np
import pytest

from gesture_swipe.gestures import Pose
from gesture_swipe.poses import FINGERS, classify


def hand(*straight):
    """A fake hand with the given fingers (0 = index ... 3 = pinky) straight."""
    joints = np.zeros((21, 3))
    for i, (mid, tip) in enumerate(FINGERS):
        joints[mid] = (i * 0.02, 0.06, 0)
        joints[tip] = (i * 0.02, 0.10 if i in straight else 0.03, 0)
    return joints


@pytest.mark.parametrize(
    "straight, pose",
    [
        ((0, 1, 2, 3), Pose.OPEN_PALM),
        ((0, 1, 2), Pose.OPEN_PALM),  # one lazy finger is fine
        ((1, 2, 3), Pose.OPEN_PALM),
        ((0, 1), Pose.TWO_FINGERS),
        ((0,), Pose.OTHER),
        ((), Pose.FIST),
    ],
)
def test_classify(straight, pose):
    assert classify(hand(*straight)) is pose
