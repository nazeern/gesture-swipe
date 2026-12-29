"""Entry point: camera -> tracker -> detector -> action."""

import argparse
import time

import cv2

from . import preview
from .control.dispatch import dispatch
from .detection import GestureDetector
from .tracker import HandTracker


def main():
    parser = argparse.ArgumentParser(prog="gesture_swipe", description=__doc__)
    parser.add_argument("--live", action="store_true", help="actually control the Mac")
    parser.add_argument("--no-preview", action="store_true", help="hide the webcam window")
    parser.add_argument("--camera", type=int, default=0, help="camera index")
    args = parser.parse_args()

    tracker = HandTracker()
    detector = GestureDetector()
    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise SystemExit("Can't open the camera. Allow it in System Settings > Privacy & Security.")

    print("LIVE" if args.live else "DRY RUN (add --live to control the Mac)", "- Ctrl+C to quit")
    message = ""
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                raise SystemExit("The camera stopped returning frames.")
            frame = cv2.flip(frame, 1)  # mirror, so left and right match yours
            now = time.monotonic()
            hand = tracker.find(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), now)

            gesture = detector.update(now, hand)
            if gesture:
                message = dispatch(gesture, args.live)
                print(message)

            if not args.no_preview and not preview.show(frame, hand, message, args.live):
                break
    except KeyboardInterrupt:
        pass
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
