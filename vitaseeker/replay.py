import re


def parse_k210(line):
    match = re.fullmatch(rb'([0-9]{1,3}),([0-9]{1,3}),([FRBHLA])\r?\n', line)
    if not match:
        raise ValueError('invalid observation')
    x, y, label = match.groups()
    if int(x) >= 320 or int(y) >= 240:
        raise ValueError('outside display')
    return int(x), int(y), label.decode('ascii')


class Gate:
    """Require two distinct known modalities. Aliases refer to one source."""
    ALIASES = {'vision': 'vision', 'camera': 'vision', 'audio': 'audio',
               'microphone': 'audio', 'radar': 'radar'}

    @classmethod
    def source(cls, name):
        if isinstance(name, str):
            return cls.ALIASES.get(name.strip().lower())
        return None

    # 作品集整理阶段新增。默认仍需连续三帧。
    def __init__(self, *, window=3):
        if type(window) is not int or window <= 0:
            raise ValueError('window must be a positive integer')
        self.window = window
        self.streak = 0

    def update(self, confidence, valid_sensors):
        sensors = set()
        if isinstance(valid_sensors, (list, tuple, set, frozenset)):
            for name in valid_sensors:
                source = self.source(name)
                if source:
                    sensors.add(source)
        ok = (type(confidence) in (float, int) and 0.75 < confidence <= 1
              and len(sensors) >= 2)
        self.streak = min(self.window, self.streak + 1) if ok else 0
        return self.streak == self.window


if __name__ == '__main__':
    gate = Gate()
    for score in [0.81, 0.75, 0.83, 0.84, 0.85]:
        print(score, gate.update(score, ['vision', 'radar']))
