from pathlib import Path

import cv2

from gaze import GazeWatcher, State, L_LID_TOP, L_LID_BOTTOM, R_LID_TOP, R_LID_BOTTOM
from player import VideoPlayer


VIDEO_PATH = Path(__file__).parent / "assets" / "gut-genug.mov"


# colors are BGR (OpenCV's convention), not RGB
EYE_COLOR = (140, 50, 20)         # deep navy blue (BGR)
BANNER_FILL = (60, 40, 25)        # deep charcoal-navy
BANNER_ACCENT = (180, 200, 80)    # soft teal stripe


def draw_banner(frame, text: str) -> None:
    h, w = frame.shape[:2]
    # Full-width slab at the very top, with a thin accent stripe under it
    bar_h = 64
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, bar_h), BANNER_FILL, -1)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
    cv2.rectangle(frame, (0, bar_h), (w, bar_h + 4), BANNER_ACCENT, -1)

    # Italic script-like font, left-aligned with a leading bullet
    font = cv2.FONT_HERSHEY_TRIPLEX
    label = f">>  {text.lower()}"
    (tw, th), _ = cv2.getTextSize(label, font, 0.95, 2)
    cv2.putText(
        frame, label, (24, (bar_h + th) // 2),
        font, 0.95, (240, 240, 255), 2, cv2.LINE_AA,
    )


def draw_eye_boxes(frame, lm) -> None:
    h, w = frame.shape[:2]
    for top_i, bot_i in [(L_LID_TOP, L_LID_BOTTOM), (R_LID_TOP, R_LID_BOTTOM)]:
        cx = int((lm[top_i].x + lm[bot_i].x) / 2 * w)
        cy = int((lm[top_i].y + lm[bot_i].y) / 2 * h)
        # Crosshair-style brackets in each corner instead of a full box
        s, c = 45, 12  # half-size, corner length
        for dx in (-s, s):
            for dy in (-s, s):
                cv2.line(frame, (cx + dx, cy + dy), (cx + dx - c if dx > 0 else cx + dx + c, cy + dy), EYE_COLOR, 5)
                cv2.line(frame, (cx + dx, cy + dy), (cx + dx, cy + dy - c if dy > 0 else cy + dy + c), EYE_COLOR, 2)


def main() -> None:
    if not VIDEO_PATH.exists():
        print(f"Missing video: {VIDEO_PATH}")
        print("Drop your Gut Genug video at assets/gut-genug.mov and rerun.")
        return

    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("Could not open webcam")
        return

    watcher = GazeWatcher()
    player = VideoPlayer(VIDEO_PATH)

    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                continue
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            state, debug = watcher.update(rgb)

            if debug.get("face"):
                draw_eye_boxes(frame, debug["landmarks"])
                ratio = debug["iris_ratio"]
                cv2.putText(
                    frame, f"iris ratio: {ratio:.3f}  state: {state.name}",
                    (20, frame.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (60, 220, 255), 2, cv2.LINE_AA,
                )

            if state is State.DOOMSCROLLING:
                player.play()
                draw_banner(frame, "gut genug, lock in")
            else:
                player.stop()
                if state is State.SUSPECT:
                    draw_banner(frame, "eyes up...")

            cv2.imshow("gut genug tracker", frame)
            if cv2.waitKey(1) == 27:  # ESC
                break
    finally:
        player.stop()
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
