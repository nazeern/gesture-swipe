"""Finds a hand in a camera frame using MediaPipe."""

from pathlib import Path

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

from .gestures import Hand
from .poses import classify

MODEL = Path(__file__).parent.parent / "models" / "gesture_recognizer.task"
PALM_POINTS = [0, 5, 9, 13, 17]  # wrist and knuckles: steadier than fingertips


class HandTracker:
    def __init__(self):
        if not MODEL.exists():
            raise SystemExit(f"Missing model file: {MODEL}\nSee the README to download it.")
        self.recognizer = vision.GestureRecognizer.create_from_options(
            vision.GestureRecognizerOptions(
                base_options=BaseOptions(model_asset_path=str(MODEL)),
                running_mode=vision.RunningMode.VIDEO,
            )
        )

    def find(self, rgb: np.ndarray, t: float) -> Hand | None:
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.recognizer.recognize_for_video(image, int(t * 1000))
        if not result.hand_landmarks:
            return None

        points = np.array([(p.x, p.y) for p in result.hand_landmarks[0]])
        x, y = points[PALM_POINTS].mean(axis=0)
        joints = np.array([(p.x, p.y, p.z) for p in result.hand_world_landmarks[0]])
        return Hand(t, float(x), float(y), classify(joints))
