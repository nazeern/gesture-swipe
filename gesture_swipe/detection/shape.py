"""Shape changes: close an open palm into a fist, or open it again, like a conductor."""

from math import dist

from ..gestures import Gesture, Hand, Pose

# new pose -> gesture
CHANGES = {
    Pose.FIST: Gesture.PALM_TO_FIST,
    Pose.OPEN_PALM: Gesture.FIST_TO_PALM,
}

# Tuning knobs. Distances are fractions of the frame, times are seconds.
SETTLE = 0.2  # a shape must be shown this long to count
MAX_CHANGE = 0.5  # longest time allowed between one shape and the next
STILL_RADIUS = 0.08  # the hand must stay roughly in place
AFTER_SWIPE = 0.6  # ignore shapes this long after a swipe


class ShapeDetector:
    def __init__(self):
        self.candidate: Hand | None = None  # first sighting of the shape being shown
        self.settled: Hand | None = None  # latest sighting of the last shape that counted
        self.blocked_until = float("-inf")

    def update(self, t: float, hand: Hand | None) -> Gesture | None:
        if t < self.blocked_until or hand is None or hand.pose not in CHANGES:
            self.candidate = None
            return None

        if (
            self.candidate is None
            or hand.pose is not self.candidate.pose
            or _moved(hand, self.candidate)
        ):
            self.candidate = hand
        if t - self.candidate.t < SETTLE:
            return None

        before, self.settled = self.settled, hand
        if before is None or before.pose is hand.pose:
            return None
        if self.candidate.t - before.t > MAX_CHANGE or _moved(hand, before):
            return None
        return CHANGES[hand.pose]

    def block_after_swipe(self, t: float):
        self.settled = None
        self.blocked_until = t + AFTER_SWIPE


def _moved(a: Hand, b: Hand) -> bool:
    return dist((a.x, a.y), (b.x, b.y)) > STILL_RADIUS
