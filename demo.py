"""Synthetic inputs only. The original coordinate line has no sample times."""
from vitaseeker.samples import SampleTimeline
from vitaseeker.cadence import trace
from vitaseeker.legacy import examples


def main():
    print('三条相同的 K210 模拟报文，实际来源却不同。')
    for note, report in examples():
        print(report.wire.decode().strip(), '｜', note)
    print('下面的连续帧实验另行提供融合分数和时间，串口文本没有这些字段。')
    print('模拟视觉和雷达同时有效，分数固定为 0.83，连续三帧才提示。')
    for times in ([0, 100, 200, 300, 400], [0, 100, 400, 500, 600], [0, 600, 1200]):
        rows = list(trace(times))
        first = next((f'{t} ms' for t, _, alert in rows if alert), '未触发')
        print(f'到达时间 {times} ms，连续计数 {[n for _, n, _ in rows]}，首次提示 {first}。')

    print('固定在 0、100、200 ms 收包，比较两种雷达采样情况。')
    for label, stamps in [('每次更新', (0, 100, 200)), ('重复首条', (0, 0, 0))]:
        gate = SampleTimeline(max_age_ms=300)
        for now, stamp in zip((0, 100, 200), stamps):
            alert = gate.update(now, .83, {'camera': now, 'radar': stamp})
        print(f'雷达{label}，采样时间 {stamps} ms，第三次收包时'
              + ('发出提示。' if alert else '未触发。'))


if __name__ == '__main__':
    main()
