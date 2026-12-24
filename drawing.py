"""Everything that draws on the frame. All sizes scale with the frame's resolution."""

import cv2

from hand import Hand

# Colours are BGR (OpenCV's order), not RGB
LEFT_COLOR = (250, 75, 0)
RIGHT_COLOR = (30, 0, 210)
FPS_COLOR = (0, 255, 0)

# Sizes are designed for 720p; `scale` adjusts them at other resolutions
BASE_HEIGHT = 720
POINT_RADIUS = 5
LINE_THICKNESS = 2
TEXT_THICKNESS = 1
FONT_SCALE = 1.6
LABEL_GAP = 65  # px between the top of the hand and its label

# Pairs of landmark numbers joined by a line in the skeleton
# (0 = wrist, 1-4 thumb, 5-8 index, 9-12 middle, 13-16 ring, 17-20 pinky)
HAND_CONNECTIONS = [
    (1, 2), (2, 3), (3, 4),  # thumb
    (5, 6), (6, 7), (7, 8),  # index
    (9, 10), (10, 11), (11, 12),  # middle
    (13, 14), (14, 15), (15, 16),  # ring
    (17, 18), (18, 19), (19, 20),  # pinky
    (0, 1), (0, 5), (0, 17),  # wrist to the base of the hand
    (5, 9), (9, 13), (13, 17),  # across the knuckles
]  # fmt: skip


def scale_for(frame) -> float:
    """How much to scale drawing sizes for this frame: 1.0 at 720p, 1.5 at 1080p."""
    return frame.shape[0] / BASE_HEIGHT


def _px(value: float, scale: float) -> int:
    """Scale a size and make it a whole number of at least 1 (OpenCV requires ints)."""
    return max(1, round(value * scale))


def draw_hand(frame, hand: Hand, scale: float, caption: str = "") -> None:
    """Draw one hand's skeleton, points and label. `caption` adds a line under the label."""
    color = LEFT_COLOR if hand.label == "Left" else RIGHT_COLOR

    # lines first, then dots on top, so the dots aren't covered
    for a, b in HAND_CONNECTIONS:
        cv2.line(
            frame,
            hand.points[a],
            hand.points[b],
            color,
            _px(LINE_THICKNESS, scale),
            cv2.LINE_AA,
        )
    for point in hand.points:
        cv2.circle(
            frame, point, _px(POINT_RADIUS, scale), color, -1, cv2.LINE_AA
        )  # -1 = filled

    # label just above the hand's bounding box, whatever the resolution
    left = min(x for x, _ in hand.points)
    top = min(y for _, y in hand.points)
    text = f"{hand.label.lower()}, confidence: {hand.score:.2f}"
    if caption:
        text += f"\n {caption}"
    cv2.putText(
        frame,
        text,
        (left, top - _px(LABEL_GAP, scale)),
        cv2.FONT_HERSHEY_PLAIN,
        FONT_SCALE * scale,  # font scale can be a float
        color,
        _px(TEXT_THICKNESS, scale),
        cv2.LINE_AA,
    )


def draw_fps(frame, fps: float, scale: float) -> None:
    """Draw the FPS readout in the top-left corner."""
    cv2.putText(
        frame,
        f"FPS: {fps:.0f}",
        (_px(10, scale), _px(30, scale)),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0 * scale,
        FPS_COLOR,
        _px(2, scale),
        cv2.LINE_AA,
    )
