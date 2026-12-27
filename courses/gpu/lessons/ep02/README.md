# 体素与表面 · EP02 送审

[完整视频](../../../../out/gpu/lessons/ep02/EP02-review.mp4) · [本机章节与逐句定位](../../../../out/gpu/lessons/ep02/index.html) · [教学设计](design.md) · [中文旁白](script.txt) · [时间轴](timeline.json) · [实验数据](trace.json) · [工程检查](delivery.json) · [审阅登记](review.json)

P5 教学设计与 P6 正式成片已完成，等待创作者独立审片。`courses/gpu/videos.json` 中 `gpu-02` 保持 `planned`，未经创作者确认不标 `reviewed`。

## 本版时间轴

成片为 1920×1080、24 fps，21,867 帧，时长 15 分 11.125 秒。25 个导航点，194 句配音与字幕。主要章节如下。

| 起点 | 教学内容 |
|---|---|
| 00:00 | 位置与下标。从顶边三格到列表赋值，沿三个方向编号，再从 16 还原坐标。 |
| 03:40.25 | 共享面与空格。从共面邻居、占用和朝向推导六位掩码，追踪真实着色器如何写入输出。 |
| 09:19.00 | 表面变化。从顶面中央、角块、空腔和棱上的变化推导通式，验证局部更新的适用条件。 |

关键文件有 [实验程序](experiment.py)、[源码摘录及推导动画](explain.py)、[场景](scenes.py)、[原件与录音复验](verify.py)、[成片抽帧检查](check_shots.py)。[关键帧图版](../../../../out/gpu/lessons/ep02/sample.jpg)和[抽帧读数](../../../../out/gpu/lessons/ep02/shots.json)可与完整视频一起审阅。

## 验证范围

- 已在 Intel RaptorLake-S Mobile Graphics Controller 上运行 OpenGL 4.3 计算着色器。边长从 1 到 5，225 个单格移除案例均逐格比较全量、局部和 CPU 参考，检查面数增量。没有据此推断硬件加速比。
- 原件核对包括 Python 官方教程的列表改错、GLSL 方向数组、实心判断、掩码循环及写出。语音使用本轮授权的云扬录音及相同句子的本地缓存。课程原件和工程文件留在本地。
- 机器检查、分镜查看和重点片段试听分开记录。字幕画面与录音波形的比对无法检出同一份底稿里的误读。独立审片与真人试学仍待完成。
- 同机旧版备份位于 .runtime/ep02-before。成片及配音在 Git 忽略范围，迁移时须另带所需资产。复验优先读现有结果。需要重建时在副本操作，score、film、experiment、deliver 和 player 均会写入文件。

## 复现命令

在仓库根目录按 `courses/gpu/operations.md` 初始化 `$env:UV_CACHE_DIR`、`$env:PYTHONPATH` 与 `$py` 后，于 `courses/gpu/lessons/ep02/` 执行。正式配音已保存在 `assets/voice/ep02/`，无需联网重合成。

~~~powershell
& $py -B verify.py
# 仅在副本中重跑 GPU 计算实验（不改动 film03/mesh.json）
& $py -B experiment.py
& $py -B score.py
& $py -B film.py board
& $py -B film.py draft
& $py -B film.py full
& $py -B deliver.py
& $py -B player.py
& $py -B check_shots.py
~~~
