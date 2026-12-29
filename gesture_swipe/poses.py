"""Names a hand shape from its joints. Lenient, so an angled hand still counts."""

import numpy as np

from .gestures import Pose

WRIST = 0
# (middle joint, tip) for index, middle, ring and pinky. Thumbs are too variable to use.
FINGERS = [(6, 8), (10, 12), (14, 16), (18, 20)]
STRAIGHT = 1.15  # lower is more forgiving


def classify(joints: np.ndarray) -> Pose:
    """joints: 21 x 3 array of MediaPipe's 3D hand landmarks."""
    reach = np.linalg.norm(joints - joints[WRIST], axis=1)
    index, middle, ring, pinky = (reach[tip] > STRAIGHT * reach[mid] for mid, tip in FINGERS)
    if index and middle and not ring and not pinky:
        return Pose.TWO_FINGERS
    straight = sum(map(bool, (index, middle, ring, pinky)))
    if straight >= 3:
        return Pose.OPEN_PALM
    if straight == 0:
        return Pose.FIST
    return Pose.OTHER
