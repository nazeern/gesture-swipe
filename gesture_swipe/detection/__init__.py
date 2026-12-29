"""Turns a stream of hand observations into gestures."""

from ..gestures import Gesture, Hand
from .shape import ShapeDetector
from .swipe import SwipeDetector


class GestureDetector:
    """Combines the individual detectors. Add new kinds of gesture here."""

    def __init__(self):
        self.swipe = SwipeDetector()
        self.shape = ShapeDetector()

    def update(self, t: float, hand: Hand | None) -> Gesture | None:
        swipe = self.swipe.update(t, hand)
        if swipe:
            # A hand relaxing after a swipe shouldn't count as a shape change.
            self.shape.block_after_swipe(t)
            return swipe
        return self.shape.update(t, hand)
