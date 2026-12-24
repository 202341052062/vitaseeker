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

固定输入分数，观察间隔 100 ms 与 600 ms 的三帧计数。再运行 python -B -m vitaseeker.compare 对照 7 个合成片段。

[提示条件](vitaseeker/replay.py) · [时序检查](vitaseeker/timeline.py) · [对照样本](vitaseeker/compare.py) · [实现说明与实验边界](vitaseeker/README.md)

运行 `python -B verify.py` 即可完成所有测试与演示。

## 原型与设计

视觉给出画面中的位置，声源定位提供方向，雷达补充目标信息。方案将图像和感知数据分开回传，方便操作员对照现场画面判断。

<table>
<tr><td width="50%" valign="top"><img alt="整机正面" src="images/vitaseeker.webp" width="400"><br><b>整机正面</b><br>中央机身承载感知设备，两侧履带为移动平台提供支撑。</td><td width="50%" valign="top"><img alt="摆臂侧视" src="images/vitaseeker-2.webp" width="400"><br><b>摆臂侧视</b><br>前端的短履带可以调整接地角度，辅助主履带接近障碍物。</td></tr>
<tr><td width="50%" valign="top"><img alt="底盘结构" src="images/vitaseeker-3.webp" width="400"><br><b>底盘结构</b><br>设计图标出了履带传动与摆臂关节的位置。</td><td width="50%" valign="top"><img alt="模块布局" src="images/vitaseeker-4.webp" width="400"><br><b>模块布局</b><br>俯视图展示了机身中部的传感器、控制板与两侧履带之间的空间关系。</td></tr>
</table>

福建省大学生创新创业训练计划，2026 年 6 月结题。

程序使用合成输入验证局部逻辑，实际设备效果需要单独测试。图中的原型由项目团队完成，作品集整理阶段补充了演示和测试。
