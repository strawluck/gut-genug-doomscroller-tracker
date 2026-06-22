from __future__ import annotations

import subprocess
from pathlib import Path


def _run_osa(script: str) -> None:
    subprocess.run(
        ["osascript", "-e", script],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def _screen_size() -> tuple[int, int]:
    # Ask Finder for the desktop window bounds — returns "0, 0, width, height".
    script = 'tell application "Finder" to get bounds of window of desktop'
    try:
        out = subprocess.check_output(
            ["osascript", "-e", script], stderr=subprocess.DEVNULL, text=True
        ).strip()
        parts = [int(p.strip()) for p in out.split(",")]
        return parts[2], parts[3]
    except Exception:
        return 1440, 900  # safe fallback


class VideoPlayer:
    def __init__(self, video_path: Path, window_bounds: tuple[int, int, int, int] | None = None):
        self.video_path = video_path.resolve()
        if window_bounds is None:
            sw, sh = _screen_size()
            # (left, top, right, bottom) — left-aligned, fill the display
            window_bounds = (0, 0, sw, sh)
        self.window_bounds = window_bounds
        self._playing = False

    @property
    def is_playing(self) -> bool:
        return self._playing

    def play(self) -> None:
        if self._playing:
            return
        l, t, r, b = self.window_bounds
        script = f'''
        tell application "QuickTime Player"
            activate
            set doc to open POSIX file "{self.video_path}"
            tell doc
                play
                set presenting to false
                tell front window
                    set bounds to {{{l}, {t}, {r}, {b}}}
                end tell
            end tell
        end tell
        '''
        _run_osa(script)
        self._playing = True

    def stop(self) -> None:
        if not self._playing:
            return
        name = self.video_path.name
        script = f'''
        tell application "QuickTime Player"
            repeat with d in documents
                try
                    if (name of d) is "{name}" then
                        stop d
                        close d saving no
                    end if
                end try
            end repeat
        end tell
        '''
        _run_osa(script)
        self._playing = False
