# 本机实验记录 · 第一轮

环境为 Windows、i7-13650HX（20 逻辑处理器）、约 15.69 GiB 内存、RTX 4060 Laptop GPU 8188 MiB、驱动 616.87，Node 24.16、PowerShell 7.7、FFmpeg 6.1.1。启动时 E 盘约 37 GiB 可用。未改系统配置。实验依赖只在 art01 安装。

## GPU 计算

[原始 42 行](gemm.csv) · [程序](gemm.ps1)。CUDA Toolkit 的 nvcc 未在 PATH 找到。通过本机 nvcuda.dll 调用 CUDA Driver API，手写 PTX 7.8、目标 sm_89，驱动 JIT。CPU 以独立三重循环按转置副本索引，核对每个结果。每轮先把结果填为 NaN，再预热一次。小整数输入在 −4 到 4 之间，512 项最坏绝对和 8192，单精度可以精确表示。每组 7 轮，交替先后顺序，每次批量启动 16 次后同步，主机计时除以 16，不含输入复制、创建上下文、JIT 和预转置。读回发生在整批结束后。

| 方阵阶数 | 原样中位数 ms | 原样最小–最大 | 转置中位数 ms | 转置最小–最大 | 转置 / 原样 |
|---|---:|---:|---:|---:|---:|
| 128 | 0.014231 | 0.008381–0.032962 | 0.047337 | 0.046750–0.117500 | 3.33 |
| 256 | 0.042500 | 0.042194–0.111406 | 0.325037 | 0.323781–0.415269 | 7.65 |
| 512 | 0.305306 | 0.288081–0.405394 | 2.685550 | 2.554500–2.780706 | 8.80 |

完整输出比较 14 × (128² + 256² + 512²) = 4,816,896 个位置，未发现不一致。以 2N³ 计，512 阶约为 879 和 100 GFLOP/s。这里含主机发射和一次同步摊销，重复使用相同缓冲区，频率与缓存状态未锁定。只比较两个简单实现。与库函数峰值、CPU 速度或端到端模型性能没有直接换算关系。

## 渲染

每版 1920×1080，24 fps，H.264 yuv420p，无音轨。时间为单次运行，绘图计时从开始构图到取出 RGBA 缓冲区，整段含管道和编码收尾，两个阶段可能重叠。

| 输出 | 帧数 | 绘图与取像 s | 总耗时 s | 文件字节 |
|---|---:|---:|---:|---:|
| 暖光 x264 veryfast CRF15 | 528 | 25.00 | 26.98 | 6676867 |
| 暖光 NVENC p5 CQ16 | 528 | 23.79 | 26.08 | 10679022 |
| 朱墨 NVENC | 528 | 23.82 | 26.01 | 14161074 |
| 线稿 NVENC | 528 | 19.28 | 21.38 | 10389524 |
| 访存 NVENC | 768 | 未采样 | 未采样 | 1206697 |

另用同一份暖光 x264 文件作为输入，解码后分别重编码一次。libx264 veryfast CRF16 耗时 2.85 秒、6164058 字节、相对输入 SSIM 0.99744。NVENC p5 CQ16 耗时 1.94 秒、9871082 字节、SSIM 0.99672。两者非等码率、非等质量，参照物也经过压缩。这个实验只能说明这些参数下的速度和体积差异。NVENC 负责视频编码，场景投影和绘图仍在 CPU 侧，首要优化候选是减少静止帧反复绘制与跨进程像素搬运。尚未实测通用分层缓存、GPU 着色器或离线光追引擎。CPU/GPU 利用率、显存峰值与功耗未连续采样。

检查了四段的宽高、帧数、时长，FFmpeg blackdetect 未报告黑段，审阅了五个对应时间点及访存四帧。艺术版合成到数学层，访存版为独立实验。合辑用硬切并排放映，未拟制成一堂有旁白的课。

## 复现

从新仓库根目录在 PowerShell 执行。先确保本机有微软雅黑、ffmpeg、ffprobe、Node 与 NVENC。生成网页另需本地原件和 Poppler。重新测量的表格单独保存，避免覆盖拍片时的读数。

~~~powershell
New-Item -ItemType Directory -Force out/gpu/research/round1
pwsh -NoProfile -File courses/gpu/research/gemm.ps1 > out/gpu/research/round1/repeat.csv
Push-Location courses/gpu/research/art01
npm ci --ignore-scripts --no-fund --no-audit
node render.mjs clay
node render.mjs print
node render.mjs plan
node access.mjs
Pop-Location
pwsh -NoProfile -File courses/gpu/research/assemble.ps1
~~~

render.mjs 接受 CODEC=libx264 环境变量复现暖光基线。access.mjs 直接读取已提交的 gemm.csv。图版来自本机原件，只在被忽略的 out 生成，分发前另查许可。网页的相对路径依赖仓库结构。

### Vortex 本机快照 SHA-256

- tests/regression/sgemm/kernel.cpp　FF51ADE9B547C585486695BB5880A9C745F1BB391442E4EBF7385C285D8FA5CE
- tests/regression/sgemm_tcu/kernel.cpp　594DF4C4BCFEAAC1F3DAB330FC2DDE6EF95CD6EF40F497333392F708D23C33DA
- hw/rtl/tcu/VX_tcu_pe.sv　6F8E3C3A44452B2970221E03B349BEFAED9498A0902EDAA7A07500C0F01F2AA8
- hw/rtl/fpu/VX_fma_unit_rtl.sv　89FC2379130DF51F054BD5392A033F55EA27829B73A9E5604C5F822B98BAC288
