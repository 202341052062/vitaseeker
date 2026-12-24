import unittest
from vitaseeker.replay import Gate, parse_k210
from vitaseeker.timeline import Timeline


class ProjectTests(unittest.TestCase):
    def test_observation(self):
        self.assertEqual(parse_k210(b'160,120,F\n'), (160, 120, 'F'))
        for line in [b'Hello', b'320,120,F\n', b'0,240,R\n', b'1,2,X\n']:
            self.assertRaises(ValueError, parse_k210, line)

    def test_gate_reset(self):
        gate = Gate()
        both = ['vision', 'radar']
        self.assertEqual([gate.update(x, both) for x in [.9,.75,.8,.9,.8]], [False]*4+[True])
        self.assertFalse(gate.update(.99, ['vision']*2))
        self.assertFalse(gate.update(float('nan'), both))

    def test_gap(self):
        t = Timeline()
        flags = [t.update(i, .9, ['camera', 'audio']) for i in [0,100,400,500,600]]
        self.assertEqual(flags, [False,False,False,False,True])
        self.assertRaises(ValueError, t.update, 600, .9, ['camera','audio'])
        self.assertRaises(ValueError, t.update, 400, .9, ['camera','audio'])

    def test_no_duplicate_or_unknown_modalities(self):
        for sensors in (['camera','VISION'], ['radar','bad'], 'audio', None,
                        ['microphone', 'audio'], ['', 'camera']):
            gate = Gate()
            for _ in range(4):
                self.assertFalse(gate.update(0.99, sensors))

    def test_bad_confidence_clears_history(self):
        for score in (None, True, '1', -1, float('nan'), float('inf'), 1.01):
            gate = Gate()
            for x in (1, 1, score, 1, 1):
                self.assertFalse(gate.update(x, ['radar', 'vision']))

    def test_gap_endpoint(self):
        for time, expected in ((300, True), (301, False)):
            t = Timeline()
            states = [t.update(n, .8, ['camera','audio']) for n in (0,150,time)]
            self.assertEqual(states, [False,False,expected])

    def test_invalid_time_cannot_advance_clock(self):
        t = Timeline()
        for time in (True, -1, float('nan'), 0.5):
            self.assertRaises(ValueError, t.update, time, .9, ['vision','audio'])
        self.assertIsNone(t.last)
