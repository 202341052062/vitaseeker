"""作品集整理阶段新增。人工标注的合成流，按帧与按片段分别计数。"""
from .timeline import Timeline

PAIR = ('vision', 'radar')
# Arrival order: receiver time in ms, episode, truth, confidence, sources.
SAMPLES = (
    (0, 'noise', False, .30, PAIR),
    (100, 'noise', False, .90, PAIR),
    (200, 'noise', False, .75, PAIR),
    (300, 'stable', True, .83, PAIR),
    (400, 'stable', True, .83, PAIR),
    (350, 'stable', True, .12, PAIR),
    (500, 'stable', True, .83, PAIR),
    (600, 'stable', True, .83, PAIR),
    (700, 'stable', True, .83, PAIR),
    (800, 'aliases', False, .97, ('camera', 'vision')),
    (900, 'aliases', False, .97, ('microphone', 'audio')),
    (1000, 'brief', True, .83, PAIR),
    (1100, 'brief', True, .83, PAIR),
    (1200, 'quiet', False, .32, PAIR),
    (1300, 'gap', True, .83, PAIR),
    (1400, 'gap', True, .83, PAIR),
    (1600, 'gap', True, .83, PAIR),
    (1800, 'return', True, .83, PAIR),
    (1900, 'return', True, .83, PAIR),
    (2000, 'return', True, .83, PAIR),
)


def confusion(pairs):
    """Return TP, FP, FN, TN in that order."""
    pairs = list(pairs)
    return tuple(pairs.count(pair) for pair in
                 ((True, True), (False, True), (True, False), (False, False)))


def evaluate(window):
    timeline = Timeline(window=window)
    frames, rejected = [], []
    episodes = {}
    for ms, name, truth, score, sources in SAMPLES:
        try:
            alert = timeline.update(ms, score, sources)
        except ValueError:
            if timeline.last is None or ms > timeline.last:
                raise
            rejected.append(ms)
            continue
        frames.append((truth, alert))
        item = episodes.setdefault(name, dict(truth=truth, start=ms, first=None))
        if alert and item['first'] is None:
            item['first'] = ms
    events = confusion((e['truth'], e['first'] is not None) for e in episodes.values())
    return confusion(frames), events, episodes, rejected


if __name__ == '__main__':
    print('Synthetic replay | TP, FP, FN, TN | first / delay (ms)')
    for size in (1, 3, 5):
        frames, events, episodes, rejected = evaluate(size)
        print(f'window={size} frames={frames} events={events} rejected_ms={rejected}')
        for name, item in episodes.items():
            first = item['first']
            timing = 'none' if first is None else f"{first} / {first-item['start']}"
            print(f'  {name:8} {timing}')
