"""Thin wrappers around AppleScript and media controls."""

import ctypes
import subprocess

BROWSER_URL_SCRIPTS = {
    "com.google.Chrome": 'tell application "Google Chrome" to get URL of active tab of front window',
    "com.apple.Safari": 'tell application "Safari" to get URL of front document',
}

# Private Apple framework. Unlike the play/pause key, it has separate play and pause
# commands. It's undocumented, so a macOS update could break it.
MEDIA_REMOTE = ctypes.CDLL("/System/Library/PrivateFrameworks/MediaRemote.framework/MediaRemote")
MEDIA_REMOTE.MRMediaRemoteSendCommand.argtypes = [ctypes.c_int, ctypes.c_void_p]
MEDIA_REMOTE.MRMediaRemoteSendCommand.restype = ctypes.c_bool
PLAY, PAUSE = 0, 1


def applescript(script: str) -> str:
    result = subprocess.run(
        ["osascript", "-e", script], capture_output=True, text=True, timeout=10
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def press(key_code: int, *modifiers: str):
    """Press a key, e.g. press(124, "control") for Control + Right Arrow."""
    using = ", ".join(f"{m} down" for m in modifiers)
    suffix = f" using {{{using}}}" if modifiers else ""
    applescript(f'tell application "System Events" to key code {key_code}{suffix}')


def play():
    _media_command(PLAY)


def pause():
    _media_command(PAUSE)


def _media_command(command: int):
    """Sent to whatever macOS considers "now playing"."""
    if not MEDIA_REMOTE.MRMediaRemoteSendCommand(command, None):
        raise RuntimeError("macOS rejected the media command")


def front_app() -> str:
    """Bundle identifier of the app in front."""
    return applescript(
        'tell application "System Events" to get bundle identifier of '
        "first application process whose frontmost is true"
    )


def browser_url(app: str) -> str:
    """URL of the current tab, or "" if the app isn't a supported browser."""
    script = BROWSER_URL_SCRIPTS.get(app)
    return applescript(script) if script else ""
