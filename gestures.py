"""What each gesture IS: rules that look at a Hand's points and decide.

This is the fun part, so the rules are left for you to write. The program
runs as it is: until you fill these in, every finger reads as "down" and no
gesture is recognized.
"""

import math
from enum import Enum, auto

from hand import (
    INDEX_PIP,
    INDEX_TIP,
    MIDDLE_PIP,
    MIDDLE_TIP,
    PINKY_MCP,
    PINKY_PIP,
    PINKY_TIP,
    RING_PIP,
    RING_TIP,
    THUMB_IP,
    THUMB_TIP,
    WRIST,
    Hand,
)


class Gesture(Enum):
    """Every gesture the program knows about. Add new ones here first."""

    # auto() means 'python, number these in order for me (1, 2, 3, 4 ...)
    FIST = auto()
    OPEN_PALM = auto()
    THUMBS_UP = auto()
    PEACE = auto()


# For each finger: (tip, the joint to compare it against)
FINGERS = {
    "thumb": (THUMB_TIP, THUMB_IP),
    "index": (INDEX_TIP, INDEX_PIP),
    "middle": (MIDDLE_TIP, MIDDLE_PIP),
    "ring": (RING_TIP, RING_PIP),
    "pinky": (PINKY_TIP, PINKY_PIP),
}


def fingers_up(hand: Hand) -> dict[str, bool]:
    """Which fingers are extended, e.g. {"thumb": False, "index": True, ...}."""

    result = {}
    for name, (tip, joint) in FINGERS.items():
        tip_coord = hand.points[tip]
        joint_coord = hand.points[joint]
        wrist_coord = hand.points[WRIST]
        pinky_base = hand.points[PINKY_MCP]

        # a curled finger's tip folds back toward the wrist (or the thumb's toward the pinky),
        # so 'extended' means the tip is farther away than its joint
        if name == "thumb":
            result[name] = math.dist(pinky_base, tip_coord) > 1.1 * math.dist(
                pinky_base, joint_coord
            )
        else:
            result[name] = math.dist(wrist_coord, tip_coord) > 1.1 * math.dist(
                wrist_coord, joint_coord
            )
    return result


def count_fingers(hand: Hand) -> int:
    """How many fingers are up. Works automatically once fingers_up() does."""
    return sum(fingers_up(hand).values())  # True counts as 1, False as 0


def recognize(hand: Hand) -> Gesture | None:
    """Which gesture the hand is making, or None if it isn't a known one.

    TODO (yours): build these from fingers_up(), for example:
    - FIST: no fingers up
    - OPEN_PALM: all five up
    - PEACE: only index and middle up

    THUMBS_UP is the interesting one. In a thumbs up the hand is turned
    sideways, so the curled fingers point across the screen instead of down,
    and the "tip above the joint" rule in fingers_up() no longer means what it
    usually does. Try comparing the thumb tip against the rest of the hand
    instead (for example: is it above every other point?).
    """
    return None  # placeholder until you write the rules
