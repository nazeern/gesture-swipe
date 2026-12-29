# gesture-swipe

Control your Mac with hand gestures seen by the webcam. A local demo.

## Run

    uv run python -m gesture_swipe          # dry run: shows what it would do
    uv run python -m gesture_swipe --live   # actually does it

Press `q` in the preview window, or Ctrl+C in the terminal, to quit.

## Gestures

To swipe, move your hand quickly sideways; no pause is needed. A roughly open,
angled hand is fine (see `poses.py`). For play/pause, keep your hand in place and show each
shape for a moment.

| Gesture | Action |
|---|---|
| Open palm, swipe left / right | Next / previous space |
| Open palm, close into a fist | Pause |
| Fist, open into a palm | Play |
| Two fingers, swipe right / left (YouTube) | Faster / slower |

Pause and play are separate commands, so repeating one is harmless. They go to whatever
macOS considers "now playing", which may not be the front window. They use MediaRemote, a
private Apple framework (see `control/macos.py`) that a macOS update could break.

## Permissions

macOS grants these to your terminal app, under System Settings > Privacy & Security:

- **Camera**
- **Automation** (System Events, and your browser): to see which app and tab is in front
- **System & App Protection Override** (Accessibility before macOS 27.3): to press keys, only
  needed with `--live`. See Troubleshooting.

Space switching also needs the "Move left/right a space" shortcuts enabled under
Keyboard > Keyboard Shortcuts > Mission Control.

## Layout

    gesture_swipe/
      __main__.py        main loop
      gestures.py        Pose, Gesture, Hand
      tracker.py         MediaPipe: camera frame -> Hand
      poses.py           finger joints -> Pose
      detection/         Hand stream -> Gesture (no camera or macOS code)
      control/
        mappings.py      which gesture does what, per app
        actions.py       the things that can be done
        dispatch.py      gesture -> action
        macos.py         AppleScript and media controls
      preview.py         webcam window

## Extending

- **Remap, or add an app:** edit `control/mappings.py`.
- **New action:** add a line to `control/actions.py`.
- **New swipe pose:** add to `Pose`, `Gesture` and `poses.py`, then to `SWIPES` in `detection/swipe.py`.
- **Tuning:** the constants at the top of `detection/swipe.py` and `detection/shape.py`.

## Model

`models/` is not checked in. To download it:

    mkdir -p models && curl -fL -o models/gesture_recognizer.task \
      https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/latest/gesture_recognizer.task

## Troubleshooting

### `osascript is not allowed to send keystrokes. (1002)`

**Symptom:** dry run works, but `--live` logs
`palm swipe left: failed (... System Events got an error: osascript is not allowed to send keystrokes. (1002))`.

**Root cause:** the app hosting the terminal doesn't have permission to send keystrokes. macOS
checks the permission of that host app, not of Python or `osascript`. Dry run works because it
only asks which app is in front, which needs Automation permission only.

**Fix (macOS 27.3):** keystroke permission moved to System Settings > Privacy & Security >
**System & App Protection Override**. The section now called Accessibility is only for assistive
apps that Apple has approved. Add Terminal.app to the override, restart it, and run `--live` there.
This is based on third-party reports and is not yet confirmed on this Mac.

**Trade-off:** everything run from that terminal can then watch and simulate input and control
other apps. Switch it off when done. Avoid granting it to a terminal that hosts AI agents.

**Check it** from the terminal you'll run in (presses nothing, should print `True`):

    uv run python -c "import ctypes; print(ctypes.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices').CGPreflightPostEventAccess() & 1 == 1)"

Observed on 2026-12-29: Rex Server, after a server restart, was Accessibility-trusted but still
printed `False`, most likely because it was limited to selected apps. Restarting the Rex window
does not restart Rex Server (`rex server stop` does, and ends all sessions).
