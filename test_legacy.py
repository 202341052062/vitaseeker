"""Explicit counterexamples for the archived K210 interface."""
import unittest

from vitaseeker.legacy import LegacySender, examples
from vitaseeker.replay import parse_k210


class SenderTests(unittest.TestCase):
    def test_same_bytes_can_represent_distinct_observations(self):
        reports = [r for _, r in examples()]
        self.assertEqual([r.wire for r in reports], [b'160,120,F\n'] * 3)
        self.assertEqual([(r.vision_updated, r.audio_updated, r.coordinate_age_ms)
                          for r in reports], [(False, True, None), (True, False, 0),
                                              (False, False, 600)])

    def test_confidence_endpoints(self):
        for score, expected in [(0.75, None), (0.7501, (160, 120, 'F')),
                                (0.8, (160, 120, 'F')), (0.8001, (31, 15, 'F'))]:
            r = LegacySender().update(600, score, (31, 15))
            self.assertEqual(parse_k210(r.wire) if r else None, expected)

    def test_empty_check_consumes_period_but_vision_updates_between_checks(self):
        s = LegacySender()
        self.assertIsNone(s.update(600, .7, strengths=(10,) * 6))
        self.assertIsNone(s.update(601, .95, (10, 20)))
        self.assertIsNone(s.update(1199, .78))
        r = s.update(1200, 0, strengths=(0, 11, 11, 0, 0, 0))
        self.assertEqual(parse_k210(r.wire), (10, 20, 'R'))
        self.assertEqual(r.coordinate_age_ms, 599)
        self.assertFalse(r.vision_updated)

    def test_audio_direction_resets_each_frame(self):
        s = LegacySender()
        r = s.update(600, 0, strengths=(0, 0, 0, 0, 12, 0))
        self.assertEqual(parse_k210(r.wire)[-1], 'L')
        self.assertEqual(parse_k210(s.update(1200, .79).wire)[-1], 'F')

    def test_invalid_input_does_not_advance_clock(self):
        s = LegacySender()
        for bad in (None, (320, 0), (False, 3)):
            self.assertRaises(ValueError, s.update, 600, 1.0, bad)
        self.assertRaises(ValueError, s.update, 600, float('nan'))
        self.assertRaises(ValueError, s.update, 600, 0, None, (1, 2))
        self.assertTrue(s.update(600, 1, (0, 0)).vision_updated)
        self.assertRaises(ValueError, s.update, 600, 1, (1, 1))
