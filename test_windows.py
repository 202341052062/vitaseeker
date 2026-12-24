"""作品集整理阶段新增。多模态回放的统计回归。"""
import unittest
from vitaseeker.compare import PAIR, evaluate
from vitaseeker.timeline import Timeline


class WindowTests(unittest.TestCase):
    def test_confusion(self):
        self.assertEqual(evaluate(1)[:2], ((13, 1, 0, 5), (4, 1, 0, 2)))
        self.assertEqual(evaluate(3)[:2], ((4, 0, 9, 6), (2, 0, 2, 3)))
        self.assertEqual(evaluate(5)[:2], ((1, 0, 12, 6), (1, 0, 3, 3)))

    def test_first_alerts(self):
        for window, first in zip((1, 3, 5), (300, 500, 700)):
            _, _, items, rejected = evaluate(window)
            self.assertEqual(rejected, [350])
            self.assertEqual(items['stable']['first'], first)
            self.assertIsNone(items['aliases']['first'])
            self.assertEqual(items['brief']['first'], 1000 if window == 1 else None)
            self.assertEqual(items['gap']['first'], 1300 if window == 1 else None)

    def test_reset_retains_window(self):
        gate = Timeline(window=5)
        for _ in range(2):
            self.assertEqual([gate.update(t, .9, PAIR) for t in
                              [0, 100, 300, 400, 500, 600, 700]], [False]*6+[True])
            gate.reset()

    def test_window_validation(self):
        for bad in (0, -1, 1.0, True, '3', None):
            with self.assertRaises(ValueError):
                Timeline(window=bad)
