"""The webcam window showing what the detector sees."""

import cv2
import numpy as np

from .gestures import Hand

TITLE = "gesture-swipe (q to quit)"


def show(frame: np.ndarray, hand: Hand | None, message: str, live: bool) -> bool:
    """Draws one frame. Returns False when the user presses q."""
    if hand:
        height, width = frame.shape[:2]
        center = int(hand.x * width), int(hand.y * height)
        cv2.circle(frame, center, 12, (0, 255, 0), -1)
    _text(frame, "LIVE" if live else "DRY RUN", 30)
    _text(frame, f"pose: {hand.pose.name if hand else '-'}", 60)
    _text(frame, message, 90)
    cv2.imshow(TITLE, frame)
    return cv2.waitKey(1) & 0xFF != ord("q")


def _text(frame: np.ndarray, text: str, y: int):
    for color, thickness in (((0, 0, 0), 4), ((255, 255, 255), 1)):
        cv2.putText(frame, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, thickness)
