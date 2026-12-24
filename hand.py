"""The Hand type and the landmark numbering. No MediaPipe or OpenCV in here.

Everything else in the project (gestures, events, drawing) works with Hand,
so none of it needs to know which model produced the points.
"""

from dataclasses import dataclass

# MediaPipe's 21 landmark numbers, named so code reads `hand.points[INDEX_TIP]`
# instead of `hand.points[8]`.
# Per finger, base to tip: MCP (knuckle) -> PIP (middle joint) -> DIP -> TIP.
# The thumb's joints have different anatomical names: CMC -> MCP -> IP -> TIP.
WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20


@dataclass
class Hand:
    label: str  # "Left" or "Right" (already corrected for the mirrored frame)
    score: float  # confidence in the label, 0 to 1
    points: list[tuple[int, int]]  # 21 (x, y) pixel positions, numbered as above
