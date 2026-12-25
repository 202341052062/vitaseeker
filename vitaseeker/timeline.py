from .replay import Gate


class OutOfOrder(ValueError):
    """Duplicate or late packet on an otherwise valid receiver clock."""


class Timeline:
    # Time is measured on the receiving host in integer milliseconds.
    # 作品集整理阶段新增。断帧和手动重置都沿用所选窗口。
    def __init__(self, max_gap_ms=150, *, window=3):
        self.window = window
        if type(max_gap_ms) is not int or max_gap_ms <= 0:
            raise ValueError('gap must be positive')
        self.limit = max_gap_ms
        self.reset()

    def reset(self):
        self.last = None
        self.gate = Gate(window=self.window)

    def update(self, now, confidence, valid_sensors):
        if type(now) is not int or now < 0:
            raise ValueError('timestamp must be nonnegative integer milliseconds')
        if self.last is not None:
            delta = now - self.last
            if delta <= 0:
                raise OutOfOrder('duplicate or late packet')
            if delta > self.limit:
                self.gate = Gate(window=self.window)
        self.last = now
        return self.gate.update(confidence, valid_sensors)
