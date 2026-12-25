"""Control arrival times while changing which sensors actually updated."""
import unittest

from vitaseeker.samples import SampleTimeline
from vitaseeker.timeline import OutOfOrder


class SampleTests(unittest.TestCase):
    def test_repeated_radar_does_not_complete_window(self):
        for repeated in (False, True):
            gate = SampleTimeline(max_age_ms=300)
            alerts = [gate.update(t, .83, {'camera': t, 'radar': 0 if repeated else t})
                      for t in (0, 100, 200)]
            self.assertEqual(alerts, [False, False, not repeated])

    def test_timestamp_and_age_boundary(self):
        for stamp in (0, 1, 100, 101, True, 4.2, -1, None):
            gate = SampleTimeline(max_age_ms=99, window=1)
            self.assertEqual(gate.update(100, .9, {'audio': 95, 'radar': stamp}),
                             type(stamp) is int and stamp in (1, 100))

    def test_aliases_keep_only_latest_sample(self):
        gate = SampleTimeline(max_age_ms=100, window=1)
        self.assertFalse(gate.update(10, .9, {'camera': 9, ' VISION ': 8, 'unknown': 10}))
        self.assertFalse(gate.update(11, .9, {'vision': 9, 'radar': 11}))
        self.assertTrue(gate.update(12, .9, {'camera': 11, 'audio': 12}))

    def test_rejected_packet_cannot_consume_samples(self):
        gate = SampleTimeline(max_age_ms=100, window=2)
        self.assertFalse(gate.update(10, .9, {'camera': 1, 'radar': 1}))
        with self.assertRaises(OutOfOrder):
            gate.update(9, .9, {'camera': 8, 'radar': 8})
        self.assertTrue(gate.update(11, .9, {'camera': 8, 'radar': 8}))

    def test_low_score_consumes_and_explicit_reset_restarts_clock(self):
        gate = SampleTimeline(max_age_ms=500, window=1)
        pair = {'camera': 0, 'radar': 0}
        self.assertFalse(gate.update(0, .75, pair))
        self.assertFalse(gate.update(200, .9, pair))
        gate.reset()
        self.assertTrue(gate.update(0, .9, pair))

    def test_bad_configuration_and_inputs(self):
        for value in (True, -1, '1', 3.5):
            with self.assertRaises(ValueError):
                SampleTimeline(value)
        gate = SampleTimeline(0, window=1)
        with self.assertRaises(ValueError):
            gate.update(1, .9, ['camera', 'radar'])
        self.assertTrue(gate.update(1, .9, {'camera': 1, 'radar': 1}))
