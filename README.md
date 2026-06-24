# Gut Genug Doomscroll Tracker

A Python script that watches your eyes through your webcam and blasts the *Gut Genug* anthem in QuickTime the moment you look down at your phone. Look back up and the video closes. The point: make doomscrolling so annoying you stop doing it.

Inspired by [reinesana/doomscroll-skyrim-edition](https://github.com/reinesana/doomscroll-skyrim-edition), rewritten with a different structure and detection logic.

---

## How it works (high level)

The script does the same three things ~30 times per second:

1. **Grab a frame** from your webcam.
2. **Find your eyes** in that frame and figure out where your iris is sitting — near the top of the eye opening means you're looking down (toward your lap/phone).
3. **Decide what to do.** If your iris has been "down" for at least 0.75 seconds, open the Gut Genug video. If you look back up, close it.

There's a small **state machine** in the middle (`IDLE → SUSPECT → DOOMSCROLLING`) so a quick glance doesn't trigger anything — only sustained looking-down counts.

The code is split across three files, each with one job:

| File | Job |
|---|---|
| `main.py` | Runs the webcam loop, draws the preview UI, glues everything together |
| `gaze.py` | Decides if you're looking down (the math + state machine) |
| `player.py` | Tells QuickTime to open/close the video |

---

## Technologies used (in plain English)

- **Python 3.9+** — the language everything is written in.
- **OpenCV (`opencv-python`)** — a computer vision library. Here it's only used for two simple things: reading frames from the webcam, and drawing the preview window with the eye markers and banner text.
- **MediaPipe (`mediapipe`)** — Google's face tracking library. Given a webcam frame, it returns 478 numbered "landmark" points on your face: eye corners, eyelids, iris center, nose tip, etc. We only use a handful of them (top and bottom of each eyelid, and each iris).
- **AppleScript via `osascript`** — a macOS-only shell command that lets Python tell other apps what to do. We use it to tell QuickTime Player to open the video, play it, resize the window to fullscreen, and close it on command.

That's it — no machine learning training, no servers, no APIs. Everything runs locally on your laptop.

---

## How to run it

### One-time setup

1. Make sure you have **Python 3.9, 3.10, or 3.11** installed. (3.12 may work; 3.13 will not — MediaPipe doesn't support it yet.) Check with:
   ```
   python3 --version
   ```

2. Open Terminal, go to the project folder:
   ```
   cd "path/to/gut-genug-doomscroller-tracker"
   ```

3. Create a virtual environment (an isolated Python sandbox just for this project — nothing installs to your system):
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   You should now see `(.venv)` at the start of your terminal prompt.

4. Install the libraries:
   ```
   pip install -r requirements.txt
   ```

5. **Drop your video** into the `assets/` folder and name it `gut-genug.mov` (or `.mp4` — just update the filename in `main.py` if so).

6. **Grant camera permission** to whatever app you're running this from (Terminal, iTerm, VS Code, etc.):
   - System Settings → Privacy & Security → Camera → toggle on the app
   - Quit the app fully (Cmd+Q) and reopen it

### Every time you want to run it

```
cd "path/to/gut-genug-doomscroller-tracker"
source .venv/bin/activate
python main.py
```

A webcam preview window pops up. Look at the screen — nothing happens. Look down at your phone for ~1 second — Gut Genug fills your screen.

**To quit:** click the preview window and press **ESC**.

---

## Calibration

If the trigger feels too sensitive or too sluggish, the preview window shows a live `iris ratio` value at the bottom. Open `gaze.py` and tweak these two numbers:

```python
iris_down_enter: float = 0.30   # below this = "you're looking down" → start the timer
iris_down_exit: float = 0.55    # below this = "still looking down" → keep video playing
```

- Look at the screen, note the ratio (e.g. `0.65`).
- Look down at your phone, note the ratio (e.g. `0.35`).
- Set `iris_down_enter` to roughly halfway between them.
- Set `iris_down_exit` a bit higher (so it doesn't flicker on/off near the boundary).

The grace period (how long you have to look down before the video opens) is `grace_seconds` in the same file — currently `0.75`.

---

## Project layout

```
gut-genug-doomscroller-tracker/
├── main.py             # webcam loop + UI
├── gaze.py             # eye detection + state machine
├── player.py           # QuickTime control via AppleScript
├── requirements.txt    # Python dependencies
└── assets/
    └── gut-genug.mov   # the video that plays (you provide this)
```

---

## macOS only

This uses `osascript` and QuickTime Player, both macOS-only. Porting to Windows/Linux would mean swapping `player.py` for something like `subprocess.Popen(["vlc", path])` or using `ffplay`.
