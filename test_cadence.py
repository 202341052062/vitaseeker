"""The exact receiver deadline matters even for three qualified observations."""
import unittest

from vitaseeker.cadence import trace
from vitaseeker.replay import parse_k210
from vitaseeker.timeline import Timeline


class CadenceTests(unittest.TestCase):
    def test_fast_and_slow_sources(self):
        self.assertEqual(list(trace([0, 100, 200])),
                         [(0, 1, False), (100, 2, False), (200, 3, True)])
        self.assertEqual(list(trace([0, 600, 1200])),
                         [(0, 1, False), (600, 1, False), (1200, 1, False)])

    def test_larger_window_does_not_fix_slow_input(self):
        for n in (3, 5):
            self.assertFalse(any(r[2] for r in trace(range(0, 6000, 600), window=n)))

    def test_jitter_breaks_exact_deadline(self):
        self.assertEqual(list(trace([0, 600, 1200], gap_ms=600))[-1], (1200, 3, True))
        self.assertEqual(list(trace([0, 600, 1201], gap_ms=600))[-1], (1201, 1, False))

    def test_parse_does_not_supply_validity(self):
        x, y, direction = parse_k210(b'160,120,F\n')
        self.assertEqual((x, y, direction), (160, 120, 'F'))
        # The legacy line lacks both a score and a validity mask.
        gate = Timeline()
        for ms in (0, 100, 200):
            self.assertFalse(gate.update(ms, None, ()))
