"""Hand tracker: live webcam hand detection, finger counting and hand signs.

Run this file. The other files each do one job:
    hand.py          the Hand type and landmark numbering
    hand_tracker.py  MediaPipe: frames in, Hands out
    gestures.py      what each gesture is (finger rules)
    events.py        turns gestures into one-off on_...() calls
    drawing.py       everything drawn on screen
    fps.py           the FPS counter
"""

import time
import urllib.request
from pathlib import Path

import cv2
from drawing import draw_fps, draw_hand, scale_for
from events import GestureEvents
from fps import FpsCounter
from gestures import Gesture, count_fingers, recognize
from hand import Hand
from hand_tracker import HandTracker

# ------------------- settings -------------------

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
# Path(__file__).parent is the folder this script lives in, so the model is
# found no matter which folder you run the script from
MODEL_PATH = Path(__file__).parent / "models" / "hand_landmarker.task"

CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
WIN_NAME = "Webcam Preview"
ESC = 27
MAX_HANDS = 2  # events.py tracks hands as "Left"/"Right", so more than 2 would collide


# ------------------- model download -------------------


def ensure_model(path: Path = MODEL_PATH) -> Path:
    """Download the model the first time; reuse the saved file on every later run."""
    if not path.exists():
        print("Downloading the hand landmarker model (first run only)...")
        path.parent.mkdir(parents=True, exist_ok=True)  # create models/ if it's missing
        data = urllib.request.urlopen(
            MODEL_URL, timeout=30
        ).read()  # same as your version...
        path.write_bytes(
            data
        )  # ...but saved to disk, so the next run skips the download
    return path


# ------------------- gesture handlers -------------------
# Each runs once when its gesture starts (see events.py). Replace the prints
# with whatever you want to happen: play a sound, press a key, etc.


def on_thumbs_up(hand: Hand) -> None:
    print(f"{hand.label} hand: thumbs up!")


def on_peace(hand: Hand) -> None:
    print(f"{hand.label} hand: peace sign")


def on_fist(hand: Hand) -> None:
    print(f"{hand.label} hand: fist")


def on_open_palm(hand: Hand) -> None:
    print(f"{hand.label} hand: open palm")


# ------------------- main loop -------------------


def open_camera(width: int, height: int):
    """Open the default webcam and request a resolution (the camera may pick the closest it supports)."""
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    return camera


def main():
    events = GestureEvents()
    events.on(Gesture.THUMBS_UP, on_thumbs_up)
    events.on(Gesture.PEACE, on_peace)
    events.on(Gesture.FIST, on_fist)
    events.on(Gesture.OPEN_PALM, on_open_palm)

    # load the model before opening the camera, so a failed download doesn't leave the camera locked
    with HandTracker(ensure_model(), max_hands=MAX_HANDS) as tracker:
        camera = open_camera(CAMERA_WIDTH, CAMERA_HEIGHT)
        cv2.namedWindow(WIN_NAME, cv2.WINDOW_NORMAL)

        try:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError("Couldn't read from the webcam")
            scale = scale_for(frame)
            fps_counter = FpsCounter()

            # the loop: read frame -> detect -> recognize -> draw -> show -> waitKey
            while cv2.waitKey(1) != ESC:
                ok, frame = camera.read()
                if not ok:
                    break

                now = (
                    time.monotonic()
                )  # one clock reading, used for both the timestamp and FPS
                frame = cv2.flip(frame, 1)  # mirror the image so it feels like a mirror

                hands = tracker.detect(frame, int(now * 1000))
                detections = [(hand, recognize(hand)) for hand in hands]
                events.update(detections)

                for hand, gesture in detections:
                    caption = f"fingers: {count_fingers(hand)}"
                    if gesture is not None:
                        caption += f"  {gesture.name.lower()}"
                    draw_hand(frame, hand, scale, caption)
                draw_fps(frame, fps_counter.update(now), scale)

                cv2.imshow(WIN_NAME, frame)
        finally:
            # runs even if something above crashes, so the camera is never left locked
            camera.release()
            cv2.destroyAllWindows()
        # leaving the `with` block closes the model


if __name__ == "__main__":
    main()
