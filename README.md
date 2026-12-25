# VitaSeeker 救援机器人 · 履带平台与多传感器提示

[![Offline checks](https://github.com/202341052062/vitaseeker/actions/workflows/check.yml/badge.svg)](https://github.com/202341052062/vitaseeker/actions/workflows/check.yml)　[项目图片与介绍](https://wangnan-robotics.partedtomato.chatgpt.site/#project-vitaseeker) · [全部项目](https://github.com/202341052062/robotics-portfolio)

**省级大创主持人**　摆臂履带 / 毫米波雷达 / 声源定位 / 多传感器融合

面向视线受阻的搜救场景，履带平台搭载摄像头、雷达和麦克风阵列，为操作员提供多个方向的目标线索。

我主持项目并组织团队设计联合探测方案。后续用合成数据比较不同提示规则，检查短时目标和断帧对提示结果的影响。

## 本地演示

在仓库根目录使用 Python 3.10 或以上版本，仅依赖标准库。

```sh
python -B demo.py
```

**收到 `160,120,F`，能确认摄像头和麦克风都发现了目标吗？** [K210 发送条件回放](vitaseeker/legacy.py)给出三种会产生同一行文本的情况。声音独自触发时，坐标可以是默认中心。只有视觉更新时，方向会取默认的 F。视觉分数为 0.78 时，还可能沿用旧坐标。串口文本本身无法区分三者。

**收到三条消息，能证明雷达连续探测了三次吗？** 在下面的合成案例里，视觉每次都更新，三条消息均按时到达，融合分数都为 0.83。只改变雷达数据的采样时间。

| 接收时间（ms） | 雷达采样时间（ms） | 第三次收包时 |
| --- | --- | --- |
| 0、100、200 | 0、100、200 | 两种传感器都连续更新，发出候选提示 |
| 0、100、200 | 0、0、0 | 反复收到同一条雷达数据，未触发 |

[采样时间检查](vitaseeker/samples.py)需要额外提供每种传感器的采样时间。留存的 K210 串口文本只有坐标和方向，无法直接提供这些信息。此处用模拟数据检验判断规则，不能据此估算现场识别率。

运行 `python -B -m vitaseeker.compare`，可继续比较 1、3、5 帧规则在短目标、噪声和断帧等 7 个合成片段中的表现。

[提示条件](vitaseeker/replay.py) · [时序检查](vitaseeker/timeline.py) · [重复采样测试](test_samples.py) · [对照样本](vitaseeker/compare.py) · [实现说明与实验边界](vitaseeker/README.md)

运行 `python -B verify.py` 即可完成所有测试与演示。

## 原型与设计

视觉给出画面中的位置，声源定位提供方向，雷达补充目标信息。方案将图像和感知数据分开回传，方便操作员对照现场画面判断。

<table>
<tr><td width="50%" valign="top"><img alt="整机正面" src="images/vitaseeker.webp" width="400"><br><b>整机正面</b><br>中央机身承载感知设备，两侧履带为移动平台提供支撑。</td><td width="50%" valign="top"><img alt="摆臂侧视" src="images/vitaseeker-2.webp" width="400"><br><b>摆臂侧视</b><br>前端的短履带可以调整接地角度，辅助主履带接近障碍物。</td></tr>
<tr><td width="50%" valign="top"><img alt="底盘结构" src="images/vitaseeker-3.webp" width="400"><br><b>底盘结构</b><br>设计图标出了履带传动与摆臂关节的位置。</td><td width="50%" valign="top"><img alt="模块布局" src="images/vitaseeker-4.webp" width="400"><br><b>模块布局</b><br>俯视图展示了机身中部的传感器、控制板与两侧履带之间的空间关系。</td></tr>
</table>

福建省大学生创新创业训练计划，2026 年 6 月结题。

图中为团队原型与结构设计。回放程序在结题后补写，输入从假设的融合分数开始，未包含原始感知数据、模型训练和整机现场评估。
