"""Frames-per-second counter."""

import time


class FpsCounter:
    """Smoothed frames per second. Call update() once per frame."""

    def __init__(self, smoothing: float = 0.9):
        self.smoothing = (
            smoothing  # keep 90% of the old value each frame, mix in 10% of the new one
        )
        self.prev_time = time.monotonic()
        self.fps = 0.0

    def update(self, now: float) -> float:
        dt = now - self.prev_time  # seconds since the previous frame
        self.prev_time = now
        if dt > 0:  # guard against dividing by zero
            self.fps = self.smoothing * self.fps + (1 - self.smoothing) * (1 / dt)
        return self.fps
