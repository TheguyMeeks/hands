"""MediaPipe adapter: turns webcam frames into Hand objects.

This is the only file that touches MediaPipe. If you ever swap to a different
hand model, this is the only file that has to change.
"""

from pathlib import Path

import cv2
import mediapipe as mp

from hand import Hand

# The frame is mirrored, so MediaPipe sees each hand as the opposite one; this swaps it back
MIRROR_LABEL = {"Left": "Right", "Right": "Left"}


class HandTracker:
    """Wraps MediaPipe's HandLandmarker.

    Use it with `with`, so the model is always closed, even after a crash:

        with HandTracker(model_path) as tracker:
            hands = tracker.detect(frame, timestamp_ms)
    """

    def __init__(self, model_path: Path, max_hands: int = 2):
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,  # frames arrive in order with timestamps
            num_hands=max_hands,
        )
        self._landmarker = mp.tasks.vision.HandLandmarker.create_from_options(options)
        self._last_timestamp_ms = -1

    def detect(self, frame, timestamp_ms: int) -> list[Hand]:
        """Run the model on one BGR frame (straight from OpenCV) and return the hands found."""
        # MediaPipe refuses a timestamp that isn't larger than the last one;
        # two frames landing in the same millisecond would otherwise crash it
        timestamp_ms = max(timestamp_ms, self._last_timestamp_ms + 1)
        self._last_timestamp_ms = timestamp_ms

        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )  # MediaPipe wants RGB, OpenCV gives BGR
        mp_img = mp.Image(
            image_format=mp.ImageFormat.SRGB, data=rgb
        )  # wrap in MediaPipe's image type
        result = self._landmarker.detect_for_video(mp_img, timestamp_ms)

        height, width = frame.shape[:2]
        return _hands_from_result(result, width, height)

    def close(self) -> None:
        self._landmarker.close()

    # These two methods are what make `with HandTracker(...) as tracker:` work.
    # __enter__ runs at the start of the block; whatever it returns becomes `tracker`.
    # __exit__ runs when the block ends, whether normally or because of an exception.
    def __enter__(self) -> "HandTracker":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()


def _hands_from_result(result, width: int, height: int) -> list[Hand]:
    """Convert a HandLandmarkerResult into Hand objects with pixel coordinates.

    The leading underscore marks it as internal to this file: other files should call detect().
    """
    hands = []
    for categories, landmarks in zip(result.handedness, result.hand_landmarks):
        category = categories[0]  # each hand has a list holding one Category
        # landmarks are normalized 0-1, so multiply by the frame size to get pixels
        points = [(int(p.x * width), int(p.y * height)) for p in landmarks]
        hands.append(Hand(MIRROR_LABEL[category.category_name], category.score, points))
    return hands
