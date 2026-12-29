"""Swipes: a quick sideways movement of the hand. No pause needed."""

from collections import Counter, deque

from ..gestures import Gesture, Hand, Pose

# (pose, moving right?) -> gesture
SWIPES = {
    (Pose.OPEN_PALM, False): Gesture.PALM_SWIPE_LEFT,
    (Pose.OPEN_PALM, True): Gesture.PALM_SWIPE_RIGHT,
    (Pose.TWO_FINGERS, False): Gesture.TWO_FINGER_SWIPE_LEFT,
    (Pose.TWO_FINGERS, True): Gesture.TWO_FINGER_SWIPE_RIGHT,
}

# Tuning knobs. Distances are fractions of the frame, times are seconds.
DISTANCE = 0.15  # sideways travel needed: lower is more sensitive
WINDOW = 0.35  # the travel must happen within this long
MIN_POSE_SAMPLES = 2  # frames in the window that must show the pose (fast motion blurs)
COOLDOWN = 0.6
RETURN_BLOCK = 1.2  # ignore the opposite direction, so bringing your hand back is free


class SwipeDetector:
    def __init__(self):
        self.recent: deque[Hand] = deque()
        self.fired_at = float("-inf")
        self.fired_right = False

    def update(self, t: float, hand: Hand | None) -> Gesture | None:
        while self.recent and t - self.recent[0].t > WINDOW:
            self.recent.popleft()
        if hand is None:
            return None
        self.recent.append(hand)

        # Compare with the furthest point in the window, so a wind-up doesn't hide the swipe.
        dx, dy = max(
            ((hand.x - old.x, hand.y - old.y) for old in self.recent),
            key=lambda move: abs(move[0]),
        )
        if abs(dx) < DISTANCE or abs(dx) < 1.5 * abs(dy):
            return None

        poses = Counter(h.pose for h in self.recent if (h.pose, True) in SWIPES)
        if not poses:
            return None
        pose, count = poses.most_common(1)[0]
        if count < MIN_POSE_SAMPLES:
            return None

        right = dx > 0
        self.recent.clear()
        since_last = t - self.fired_at
        if since_last < COOLDOWN or (right != self.fired_right and since_last < RETURN_BLOCK):
            return None
        self.fired_at, self.fired_right = t, right
        return SWIPES[pose, right]
