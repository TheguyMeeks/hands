"""Turns per-frame gestures into one-off events like on_thumbs_up().

Why this exists: recognize() runs on every frame, so holding a thumbs up for
one second would call your handler 30 times. This class calls it ONCE, when
the gesture starts, and only after it has been held steady for a few frames
(so a single misread frame doesn't trigger anything).
"""

from collections import defaultdict
from collections.abc import Callable

from gestures import Gesture
from hand import Hand

Handler = Callable[[Hand], None]  # a function that takes the Hand and returns nothing


class GestureEvents:
    """Register handlers with on(), then call update() once per frame.

    Hands are tracked by label ("Left"/"Right"), so this assumes at most one of each.
    """

    def __init__(self, hold_frames: int = 5):
        self.hold_frames = hold_frames  # frames a gesture must last before it counts (~0.17 s at 30 FPS)
        self._handlers: dict[Gesture, list[Handler]] = defaultdict(list)
        self._candidate: dict[
            str, Gesture | None
        ] = {}  # what each hand is doing right now
        self._streak: dict[str, int] = {}  # how many frames in a row it's been doing it
        self._active: dict[
            str, Gesture | None
        ] = {}  # the last gesture that fired for each hand

    def on(self, gesture: Gesture, handler: Handler) -> None:
        """Call `handler(hand)` whenever `gesture` starts."""
        self._handlers[gesture].append(handler)

    def update(self, detections: list[tuple[Hand, Gesture | None]]) -> None:
        """Feed in this frame's (hand, gesture) pairs; fires any handlers that are due."""
        seen = set()
        for hand, gesture in detections:
            key = hand.label
            seen.add(key)

            # count how many frames in a row this hand has shown the same gesture.
            # Check `key in` first: .get() returns None for a hand we've never seen,
            # which would wrongly "match" a gesture of None on that hand's first frame
            if key in self._candidate and gesture == self._candidate[key]:
                self._streak[key] += 1
            else:
                self._candidate[key] = gesture
                self._streak[key] = 1

            # held long enough, and different from the last one that fired: it's a new event
            if self._streak[key] == self.hold_frames and gesture != self._active.get(
                key
            ):
                self._active[key] = gesture
                if gesture is not None:
                    for handler in self._handlers[gesture]:
                        handler(hand)

        # a hand that left the frame starts fresh when it comes back,
        # so leaving and returning with a thumbs up fires again
        for key in list(self._candidate):
            if key not in seen:
                del self._candidate[key]
                del self._streak[key]
                self._active.pop(key, None)
