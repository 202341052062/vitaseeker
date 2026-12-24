"""Timing-only counterexample using qualified synthetic scores, not K210 data."""
from .timeline import Timeline


def trace(times, *, gap_ms=150, window=3):
    timeline = Timeline(max_gap_ms=gap_ms, window=window)
    for t in times:
        # Hold confidence and sensor set constant. Only timestamps change.
        alert = timeline.update(t, 0.83, ('vision', 'radar'))
        yield t, timeline.gate.streak, alert


if __name__ == '__main__':
    print('Synthetic | time_ms, consecutive_frames, alert')
    for period, limit in ((100, 150), (600, 150), (600, 600)):
        rows = list(trace((0, period, 2*period), gap_ms=limit))
        print(f'period={period} gap={limit}: {rows}')
