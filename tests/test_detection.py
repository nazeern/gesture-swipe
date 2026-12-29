"""Simulated hand motion at 30 fps. No camera needed."""

from gesture_swipe.detection import GestureDetector
from gesture_swipe.gestures import Gesture, Hand, Pose

FPS = 30


def path(start_x, end_x, seconds, pose=Pose.OPEN_PALM):
    steps = round(seconds * FPS)
    return [(start_x + (end_x - start_x) * i / steps, pose) for i in range(1, steps + 1)]


def still(x, seconds, pose=Pose.OPEN_PALM):
    return path(x, x, seconds, pose)


def run(*segments):
    detector = GestureDetector()
    fired = []
    for i, (x, pose) in enumerate(sample for segment in segments for sample in segment):
        t = i / FPS
        hand = None if x is None else Hand(t, x, 0.5, pose)
        if gesture := detector.update(t, hand):
            fired.append(gesture)
    return fired


def test_swipe_each_direction():
    assert run(still(0.3, 0.4), path(0.3, 0.7, 0.2)) == [Gesture.PALM_SWIPE_RIGHT]
    assert run(still(0.7, 0.4), path(0.7, 0.3, 0.2)) == [Gesture.PALM_SWIPE_LEFT]


def test_two_finger_swipe():
    pose = Pose.TWO_FINGERS
    assert run(still(0.3, 0.4, pose), path(0.3, 0.7, 0.2, pose)) == [Gesture.TWO_FINGER_SWIPE_RIGHT]


def test_pose_can_be_lost_mid_swipe():
    moving = path(0.3, 0.7, 0.2, Pose.OTHER)
    assert run(still(0.3, 0.4), moving) == [Gesture.PALM_SWIPE_RIGHT]


def test_bringing_the_hand_back_is_ignored():
    fired = run(still(0.3, 0.4), path(0.3, 0.7, 0.2), still(0.7, 0.8), path(0.7, 0.3, 0.2))
    assert fired == [Gesture.PALM_SWIPE_RIGHT]


def test_slow_movement_is_not_a_swipe():
    assert run(still(0.3, 0.4), path(0.3, 0.7, 2.0)) == []


def test_swipe_needs_no_pause_first():
    assert run(path(0.3, 0.6, 0.2)) == [Gesture.PALM_SWIPE_RIGHT]
    assert run(path(0.6, 0.3, 0.2)) == [Gesture.PALM_SWIPE_LEFT]


def test_jitter_is_not_a_swipe():
    wobble = [(0.5 + 0.03 * (i % 2), Pose.OPEN_PALM) for i in range(20)]
    assert run(wobble) == []


def test_other_poses_do_nothing():
    pose = Pose.OTHER
    assert run(still(0.3, 2.0, pose), path(0.3, 0.7, 0.2, pose)) == []


def test_closing_and_opening_the_hand():
    fired = run(still(0.5, 0.5), still(0.5, 1.0, Pose.FIST), still(0.5, 0.5))
    assert fired == [Gesture.PALM_TO_FIST, Gesture.FIST_TO_PALM]


def test_half_closed_frames_in_between_are_fine():
    fired = run(still(0.5, 0.5), still(0.5, 0.2, Pose.OTHER), still(0.5, 0.5, Pose.FIST))
    assert fired == [Gesture.PALM_TO_FIST]


def test_holding_a_shape_does_nothing():
    assert run(still(0.5, 4.0)) == []
    assert run(still(0.5, 4.0, Pose.FIST)) == []


def test_brief_flicker_is_not_a_change():
    assert run(still(0.5, 0.5), still(0.5, 0.1, Pose.FIST), still(0.5, 0.5)) == []


def test_closing_while_moving_away_is_not_a_change():
    lowered = [(0.5, Pose.OPEN_PALM)] * 15 + [(0.62, Pose.FIST)] * 15
    assert run(lowered) == []


def test_shapes_far_apart_in_time_are_not_a_change():
    gone = [(None, None)] * FPS
    assert run(still(0.5, 0.5), gone, still(0.5, 0.5, Pose.FIST)) == []


def test_relaxing_into_a_fist_after_a_swipe_does_nothing():
    fired = run(still(0.3, 0.4), path(0.3, 0.7, 0.2), still(0.7, 0.2), still(0.7, 1.0, Pose.FIST))
    assert fired == [Gesture.PALM_SWIPE_RIGHT]


def test_moving_a_fist_is_not_a_swipe():
    assert run(path(0.3, 0.7, 0.2, Pose.FIST)) == []
