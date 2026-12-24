"""Offline example with synthetic inputs."""
from vitaseeker.timeline import Timeline
from vitaseeker.cadence import trace


def main():
    for times in ([0, 100, 200, 300, 400], [0, 100, 400, 500, 600]):
        gate = Timeline()
        triggers = [t for t in times if gate.update(t, 0.83, ['vision', 'radar'])]
        print('VitaSeeker | timestamps:', times, '| first indication (ms):', triggers[0])

    for period in (100, 600):
        streak = [count for _, count, _ in trace((0, period, 2*period))]
        print('VitaSeeker | period (ms):', period, '| gap limit: 150 | streak:', streak)


if __name__ == "__main__":
    main()
