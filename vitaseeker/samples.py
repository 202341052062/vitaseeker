"""Optional replay with explicit sample times on the receiver's clock."""
from collections.abc import Mapping

from .replay import Gate
from .timeline import Timeline


class SampleTimeline:
    """Only new, recent samples can vote. Use None for an invalid reading."""

    def __init__(self, max_age_ms, *, max_gap_ms=150, window=3):
        if type(max_age_ms) is not int or max_age_ms < 0:
            raise ValueError('sample age limit must be nonnegative integer milliseconds')
        self.max_age_ms = max_age_ms
        self.timeline = Timeline(max_gap_ms, window=window)
        self._latest = {}

    def reset(self):
        self.timeline.reset()
        self._latest.clear()

    def update(self, now, confidence, samples: Mapping[str, int | None]):
        """A sample is consumed once, even if the score is below threshold."""
        if type(now) is not int or now < 0:
            raise ValueError('expected receiver time in integer milliseconds')
        if not isinstance(samples, Mapping):
            raise ValueError('expected a mapping of sensor names to sample times')
        fresh = {}
        for name, stamp in samples.items():
            source = Gate.source(name)
            if not source or type(stamp) is not int or stamp < 0:
                continue
            if not 0 <= now - stamp <= self.max_age_ms:
                continue
            if stamp > self._latest.get(source, -1):
                fresh[source] = max(stamp, fresh.get(source, -1))
        # Commit only after Timeline accepts the packet. A late packet cannot
        # consume a sample that may also appear in a later, valid packet.
        alert = self.timeline.update(now, confidence, tuple(fresh))
        self._latest.update(fresh)
        return alert
