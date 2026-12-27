# 水榭 · 复现

[观看路线与研究报告](../round2.md) · [实验片](../../../../out/gpu/research/round2/WaterPavilion-709.mp4) · [审阅页面](../../../../out/gpu/research/round2/index.html)

## 使用已录制的证据

在仓库根目录用 PowerShell 7 执行。Windows 版 FFmpeg 和 ffprobe 需在 PATH，有 libass、h264_nvenc、Windows 微软雅黑、宋体、Georgia 与 Consolas。制作机使用 Node 24、Python 3.12、Intel OpenGL 与 RTX 4060 Laptop。三维镜头用 ModernGL，2D 复用第一轮 art01 的 Canvas 依赖。改用其他操作系统需要换字体、上下文和编码器。

~~~powershell
node --test tools/*.test.mjs courses/gpu/tests/*.test.mjs courses/gpu/research/film02/film.test.mjs
New-Item -ItemType Directory -Force out/gpu/research/round2 | Out-Null
npm ci --prefix courses/gpu/research/art01 --ignore-scripts --no-audit --no-fund
$env:UV_CACHE_DIR="$pwd/.runtime/uv"
uv pip install --target .runtime/lib --python 3.12 moderngl==5.12.0 glcontext==3.3.0 numpy==2.2.6 pillow==11.3.0
$env:PYTHONPATH="$pwd/.runtime/lib"
$py=uv python find 3.12
Set-Location courses/gpu/research/film02
~~~

[script.txt](script.txt) 每行一个场景，竖线前是稳定标识，斜线分隔配音。原版语音缓存在本地 assets/voice/round2，未提交。已有缓存可直接使用 sound.py。重建缺失配音前应确认讲稿获得在线合成许可。voice.py 使用 WSL 中的 edge-tts 7.3.1 云扬，逐句提交中文文本。下列命令从 film02 执行。

~~~powershell
# 仅在需要重新生成已授权配音时使用
wsl -e bash -c 'PYTHONPATH=~/pylibs/tts python3 voice.py'
~~~

~~~powershell
& $py sound.py
& $py house.py test0 test1 test2 home wide top camera back end
node draw.mjs render
& $py finish.py sample
& $py finish.py
& $py check.py
node review.mjs
~~~

重新生成会写入同名本地输出。脚本按 24 fps、每帧 1000 个 24 kHz 音频样本对齐。sound.py 生成 timeline.json、film.srt 及波形。house.py 和 draw.mjs 分别生成独立视频段。finish.py 按时间轴逐段检查帧数，烧入字幕，加入章节。check.py 做整片解码、时长、黑帧与响度检查，并生成图版。review.mjs 检查本地链接。更换配音服务、字体、驱动或采集数据后需重新审片。远端语音合成不保证相同音频。

局部修改可先执行 `node draw.mjs proof edge hold` 看图，再用 `node draw.mjs render edge hold` 更新两段，重做合成和检查。修改旁白需先运行声音步骤，检查哪些镜头时长变化。重建所用的固定分组与矩阵尺寸依赖本片讲稿，不能直接换掉 CSV 后沿用解说。

## 独立复测

~~~powershell
pwsh -NoProfile -File lab.ps1 > ../../../../out/gpu/research/round2/new.csv
wsl -e bash -c 'iverilog -g2012 -o ../../../../out/gpu/research/round2/mac mac.sv && vvp ../../../../out/gpu/research/round2/mac > ../../../../out/gpu/research/round2/new-mac.csv'
~~~

lab.ps1 引用上一级 gemm.ps1 的驱动接口和循环源码，按固定代码片段生成三个变体。修改该文件后应重查生成的 PTX。运行需要相容 NVIDIA 驱动和支持 sm_89 的设备。复测的 PTX 与屋顶坐标写入 out/gpu/research/round2/repeat，录制时的 roof.ptx、four.ptx、roof.csv 和三轮计时保留在源码目录。读回或核对失败会中断。mac.sv 依赖 Icarus Verilog 的 SystemVerilog 支持。仿真输出字段依次为两输入、使能、旧值、乘积、组合和、新值。

## 本机成片检查

本片采用 [SDR-001](../../../../docs/studio/quality.md#sdr-001)。finish.py 在合成后自动探测发行文件，check.py 复用同一检查。从仓库根目录运行 `uv run --offline --no-project --python 3.12 tools/test_sdr709.py` 可单独回归，需 FFmpeg 含 libx264 和 ffprobe。

12 分 27.167 秒，1920×1080，24 fps，17,932 帧。H.264 和 AAC，10 章、55 段、166 个字幕区间。完整解码无错误，未检出持续 0.04 秒以上的黑帧。积分响度 −17.7 LUFS，真峰值约 −0.9 dBFS。媒体文件摘要见 [qc.json](../../../../out/gpu/research/round2/qc.json)。检查包含实际成片抽帧，不等同于逐句听审、逐帧人工审查或学习者测评。
