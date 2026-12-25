"""Reproduce the K210 script's send conditions with synthetic detector output.
Coordinates here are the last box center after the original display scaling.
The extra flags are local diagnostics. They are absent from the serial line.
"""
from dataclasses import dataclass
from math import isfinite

DIRECTIONS = ('F', 'R', 'B', 'H', 'L', 'A')


@dataclass(frozen=True)
class Report:
    wire: bytes
    vision_updated: bool
    audio_updated: bool
    coordinate_age_ms: int | None  # None when using the default center


def _valid_number(x):
    return type(x) in (int, float) and isfinite(x)


class LegacySender:
    """Monotonic milliseconds since start, without device tick wraparound."""

    def __init__(self):
        self.last_check = 0
        self.last_frame = -1
        self.center = (160, 120)
        self.detected_at = None

    def update(self, ms, confidence, center=None, strengths=(0,) * 6):
        if type(ms) is not int or ms <= self.last_frame:
            raise ValueError('frame time must increase from zero or later')
        if not _valid_number(confidence) or not 0 <= confidence <= 1:
            raise ValueError('invalid confidence')
        if len(strengths) != 6 or not all(_valid_number(s) and s >= 0 for s in strengths):
            raise ValueError('expected six nonnegative sound strengths')
        visual = confidence > 0.8
        if visual:
            if not isinstance(center, (list, tuple)) or len(center) != 2:
                raise ValueError('a new detection requires a center')
            x, y = center
            if type(x) is not int or type(y) is not int or not (0 <= x < 320 and 0 <= y < 240):
                raise ValueError('center outside the display')
            self.center = (x, y)
            self.detected_at = ms

        self.last_frame = ms
        if ms - self.last_check < 600:
            return None
        self.last_check = ms  # even an empty check restarts the wait
        peak = max(strengths)
        audio = peak > 10
        if not audio and confidence <= 0.75:
            return None

        label = DIRECTIONS[strengths.index(peak)] if audio else 'F'
        age = None if self.detected_at is None else ms - self.detected_at
        x, y = self.center
        return Report(f'{x},{y},{label}\n'.encode('ascii'), visual, audio, age)


def examples():
    """Three physically different situations can give identical wire bytes."""
    sender = LegacySender()
    yield '仅声音超过阈值，坐标取默认中心', sender.update(600, 0, strengths=(11, 0, 0, 0, 0, 0))
    yield '仅视觉更新，方向取默认值', sender.update(1200, .9, (160, 120))
    yield '视觉分数 0.78，沿用前一次坐标', sender.update(1800, .78, (40, 50))


if __name__ == '__main__':
    for note, report in examples():
        print(note, report)
