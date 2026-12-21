# 一张卫生纸能挡住波塞冬之吻吗？

**V11 · 150 组配对实验，450 次二维仿真**　[查看逐次结果](results.csv) · [复核统计](summary.py) · [实验脚本](experiment.py)

保持每组的落体半径和落点不变，分别测试不放纸、一张居中平铺、两张首尾相连平铺。两张的总长度是 204 mm，中心向右偏 6 mm，没有叠在一起。

| 铺法 | 水花峰值中位数 | 峰值低于同组不放纸 | 打湿噜噜 |
|---|---:|---:|---:|
| 不放纸 | 74.0 mm | — | 4 / 150 |
| 一张，102 mm | 65.6 mm | 77 / 150 | 5 / 150 |
| 两张，204 mm | 62.3 mm | 118 / 150 | 0 / 150 |

**为什么水花变低了，反而多打湿一次？** 峰值取整个水池的最高点，打湿只看水有没有经过噜噜。第 95 组放一张时，水花最高点在中线左侧约 98 mm，噜噜却在右侧 100 mm。水花高了 8.4 mm，反而没碰到它。

| 视频选例 | 不放纸 | 一张 | 两张 | 发生接触的铺法 |
|---|---:|---:|---:|---|
| 第 66 组 | 94.5 mm | 110.2 mm | 75.6 mm | 一张 |
| 第 145 组 | 110.7 mm | 90.6 mm | 67.0 mm | 不放纸 |
| 第 95 组 | 101.3 mm | 109.7 mm | 72.0 mm | 不放纸 |

三个镜头是为展示不同现象挑选的。汇总使用全部 150 组。相差 1 次不足以说明一张纸普遍更容易打湿。两张连铺在这里没有触碰，也不保证真实环境中不会溅水。

## 数据来源与测量

感谢 [noclipepe 的 Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss/tree/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/part-2-paper)。本项目调用上游未修改的 `strip.cpp`，使用 `profiles.csv` 首个池形及 `trials.csv` 的验证集。这里提供批量重算、接触测量、回放、动画和拟音代码。上游求解器须另行取得。

- **模型**　水深 100 mm，落体最低点从水面上方 230 mm 开始，按预设轨迹运动。网格间距 6 mm，时间步长 1.5 ms，共 340 步。表层受约束的粒子表示柔性纸带。模型未标定吸水、撕裂和真实纸张刚度。
- **水花峰值**　`water_peak` 取非纸水粒子中心相对静水面的最大高度，单位 mm。`peak` 是本机重跑的上游指标，`archive_peak` 是上游归档值。按归档值，一张和两张分别有 76、115 组低于不放纸。本机重跑的两个指标均得到 77、118 组。编译与浮点差异可能影响个别轨迹，详见[上游编译对比](https://github.com/noclipepe/poseidons-kiss/tree/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/checks)。
- **打湿噜噜**　圆形检测区半径 24 mm，圆心位于中线右侧 100 mm、池底上方 221 mm，下缘比静水面高 97 mm。任一非纸水粒子中心进入或接触圆边界即记 `hit=1`，每次仿真至多计一次。圆不阻挡水流。`first_step` 记录首次接触步，未接触为 −1。上游用的轮廓目标与这里的圆形检测区不同。

## 只复核统计

从仓库根目录运行以下命令。只需 Python 3 标准库，脚本会核对配对条件并打印各组统计和发生接触的组号。

```bash
cd v11
python3 summary.py
```

## 从头重算

以下步骤都在 `v11` 目录执行。建议使用 Linux 或 WSL、Python 3.10 以上和 g++。发布数据使用 GCC 14.2.0 与 `-O3 -ffast-math`。重算会覆盖 `results.csv`，建议先在新 clone 的副本中操作。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
git clone https://github.com/noclipepe/poseidons-kiss.git upstream
git -C upstream checkout 9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5
python3 experiment.py upstream/part-2-paper
python3 detail.py upstream/part-2-paper
python3 summary.py
python3 verify.py
```

`experiment.py` 生成 450 份逐帧记录和快照，`detail.py` 补齐 7 段回放轨迹。`verify.py` 检查这些缓存及视频用到的计数和时刻。如本机数值不同，先核查编译环境与新结果，再调整视频字幕和音画时序。不要用关闭断言的方式跳过检查。

## 重新渲染视频

通过上述校验后，安装 Blender 4.3.2、Node.js 20 以上、FFmpeg 与 ffprobe（含 libx264 编码支持），以及 Noto Sans CJK SC、Noto Serif CJK SC 和 Inter 字体。建议预留至少 5 GB 磁盘空间。仓库中以建模脚本生成 `model/Lulu.blend`，`avatar.js` 内嵌缩小后的头像，渲染细节可能与原片略有不同。

```bash
npm install
blender -b --factory-startup --python-exit-code 1 -P build_lulu.py
bash render.sh
bash preview.sh
python3 qa11.py Splash-Lab-V11.mp4 Splash-Lab-V11-Outro.mp4 mix.wav
```

输出为 60 秒正片 `Splash-Lab-V11.mp4`、8 秒片尾 `Splash-Lab-V11-Outro.mp4` 和 4 秒近景 `Splash-Lab-V11-Lulu.mp4`。片尾三维角色、拟音及水面着色均不参与物理测量。
