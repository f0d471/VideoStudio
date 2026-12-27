# 第三轮实验制作工程

[研究结论](../round3.md) · [设计](design.md) · [完整讲稿](script.txt) · [审片](../../../../out/gpu/research/round3/index.html)

## 复现环境

在仓库根目录的 PowerShell 7 启动。使用共享 Python 3.12 的 moderngl 5.12、glcontext 3.3.0、numpy 2.2.6 和 pillow 11.3 环境，实际版本以本机导入为准。需要 Windows 微软雅黑和 Consolas、OpenGL 4.3、FFmpeg 与 ffprobe、NVENC、Node 24。图形上下文是 Intel RaptorLake-S Mobile，计算另用 GeForce RTX 4060 Laptop，驱动 616.87。保留配音缓存即可离线重建。审片目录为本机输出，Git 不收录媒体。首次配置可参照[前轮环境](../film02/README.md)。

~~~powershell
New-Item -ItemType Directory -Force assets/voice/round3,out/gpu/research/round3 | Out-Null
$env:UV_CACHE_DIR="$pwd/.runtime/uv"
$env:PYTHONPATH="$pwd/.runtime/lib"
$py=uv python find 3.12
Set-Location courses/gpu/research/film03
node ../../../../tools/language.mjs script.txt
~~~

## 实验与证据

下列独立复测会覆盖同名实验记录，请在副本中操作。正式看片直接使用已提交的记录。修改数值后复核旁白、字幕、图表和原有结论，特别是 timer 镜头。性能测量会波动。仿真使用 WSL Icarus 12，VCD 仅记录两格。队列数据表每拍依次为拍号、占用、读写位置、输入标签（0 表示无效）、下游接收、入口允许、实际写、实际读、旧队首、拍后占用和读写位置及队首。q21 表示容量 2，允许满时实际取出并写入。

~~~powershell
wsl -e bash -c 'sh rtl.sh'
& $py -B cuda.py > gpu.json
& $py -B lab.py
& $py -B mesh.py
~~~

cuda.py 由 CUDA Driver API 加载手写 reduce.ptx，一块 32 线程。lab.py 导入时检查 6 组队列，单独执行再检查归约与几何，写 checks.json。mesh.py 是独立的 OpenGL 计算着色器实验，输出每项为方案号、GPU 时间查询纳秒、主机提交至读回纳秒。0 全算，1 局部。space.py 的美术场景直接用方块绘制，不使用性能实验的缓冲区。

## 制作

script.txt 中斜线切成独立的配音句。只有本轮已获许可的旁白缺少录音时，才使用 WSL 中的 edge-tts 7.3.1 在线重建。后续新稿不沿用本次授权。voice.py 仅用讲稿片段合成，输出在 assets/voice/round3。相同文本使用本地缓存，远程合成声音可能改变。

~~~powershell
wsl -e bash -c 'PYTHONPATH=~/pylibs/tts python3 voice.py'
& $py -B make.py draft FIFO Grid Sum
& $py -B make.py full FIFO Grid Sum
& $py -B make.py full pixel factory plain signal hybrid definition phenomenon need predict flight cut
& $py -B gallery.py night mill basis river paint
& $py -B proof.py
& $py -B qa.py
& $py -B review.py
& $py -B collection.py
~~~

audio.py 以每帧 1000 个 24 kHz 采样为单位，按句裁静音并补观察时间。每个同名时间表项依次是场景、句序、字幕、起始帧、前留白、语音长度、后留白。make.py 由时间表驱动，board 生成设计图版，draft 是每半秒更新画面的低清动态分镜，full 输出 24 fps。画面动态读入 dock、fifo、space、grid、tree。最终 MP4 先写临时文件，再检查颜色字段并替换。qa.py 重新解码并生成字幕、海报与报告。proof.py 故意在临时目录截短一个文件测试拒收，因此预期看到一次 moov atom not found。测试通过时退出码为 0。

## 重做范围

* 单句重写会改变本句缓存与时间，重建所有包含该句的作品。run 由正片和五个变体共用，outside 同理。art 片段单独生成。
* 单片可运行 & $py -B make.py full Grid，随后重做 qa 和 review。改相机时还要检查 flight、cut、river、paint。图版和声音表比正式视频先写入，中断后应重跑受影响的整片。
* 实测重复渲染同机位、换机位、改字幕、改拍次并恢复截断的暂存文件。未实现片内断点续算，也没有自动根据指令编号重新写讲稿。源代码中仍有按本次输入设计的标注与时序。最终送审使用无 draft 后缀文件。
