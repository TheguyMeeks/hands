"""What each gesture IS: rules that look at a Hand's points and decide.

This is the fun part, so the rules are left for you to write. The program
runs as it is: until you fill these in, every finger reads as "down" and no
gesture is recognized.
"""

from enum import Enum, auto

from hand import (
    INDEX_PIP,
    INDEX_TIP,
    MIDDLE_PIP,
    MIDDLE_TIP,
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
    """Which fingers are extended, e.g. {"thumb": False, "index": True, ...}.

    TODO (yours):
    - index to pinky: a finger is up when its tip is HIGHER on screen than its
      joint in FINGERS. Remember y grows downward, so "higher" means a smaller y.
    - thumb: it folds sideways, so compare x instead of y. Which direction
      counts as "out" flips between hand.label == "Left" and "Right".
    """

    result = {}
    for name, (tip, joint) in FINGERS.items():
        tip_x, tip_y = hand.points[tip]
        joint_x, joint_y = hand.points[joint]

        # an images y axis grows down so a 'higher' y is a lower num
        if name == "thumb":
            result[name] = tip_x < joint_x if hand.label == "Right" else tip_x > joint_x
        else:
            result[name] = tip_y < joint_y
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
