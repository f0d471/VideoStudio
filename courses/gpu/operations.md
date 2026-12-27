# 正式制作环境

PowerShell 7 在仓库根目录执行。Node 24、uv 托管 Python 3.12、FFmpeg/ffprobe、Poppler、OpenGL 4.3、系统字体与媒体后端按作品检查。使用 Windows 的项目相对路径。全新机器仍需恢复外部原件、声音和字体；依赖安装见 [复现说明](research/film02/README.md)。

~~~powershell
$env:UV_CACHE_DIR="$pwd/.runtime/uv"
$env:PYTHONPATH="$pwd/.runtime/lib"
$py=uv python find 3.12
pwsh -File courses/gpu/doctor.ps1
node tools/course.mjs courses/gpu --catalog
node tools/course.mjs courses/gpu --tracks
node tools/research.mjs courses/gpu
node tools/rule-changes.mjs
& $py -B courses/gpu/curriculum/atlas.py
~~~

doctor 检查工具路径、Python 导入、OpenGL 上下文和编码器登记，检查课程顺序、资料与配音哈希、第一单元实验，运行 Node 回归。它不会合成配音或重跑 GPU 计时。NVENC 登记不能代替实际编码。独立颜色回归用 tools/test_sdr709.py。第三轮在原制作目录运行 proof.py，截断文件的负例会打印预期解码错误。课程和研究的 --complete 在尚有未讲目标或未决实验时应失败。

| 位置 | 用途和恢复 |
|---|---|
| courses 与 tools | 制作源、课程记录、研究快照与复用工具，由 Git 维护。第一轮审片使用 round1-knowledge.json |
| ../Raw/AI_Infra/GPU_Architecture | 资料与开源工程，按 references/README.md 校验 |
| assets/voice/{ep01,ep02,round2,round3} | 分集与研究片音频原件，本机忽略目录，按 voices.json 复验。新增作品单独建目录 |
| .runtime/lib 和 .runtime/uv | 本机可重建依赖，跟制作输出隔离 |
| out/gpu/lessons/ep01、ep02 | 送审片、字幕、审阅页、抽帧。仅在副本重建 |
| out/gpu/research/round1–3 | 审片、正式成片、混音和核查结果。保护已确认母版与报告 |
| out/gpu/archive/masters | 此次隔离旧调色版与三个历史动态分镜，未删除 |
| out/gpu/atlas.html | 从课程数据生成的本地检索页，可重建 |

正式成片单独备份源码提交、原件索引、最终音频、母版与检查结果。禁止用外部在线语音重合成充当原录音恢复。Git 远程仅保存版本化文件。媒体、原件与本机恢复副本仍需单独备份。

## 审阅与中间文件

在仓库根目录运行 `node tools/gallery.mjs` 重建 [本机作品索引](../../out/index.html)。页面只收录带 index.html 的 lessons 和 research 子目录。浏览器直接打开即可。更换电脑后先按各集说明恢复素材，再生成审阅页。

out/gpu/archive/work 按原相对目录保存这次归档的测试图、分镜和渲染片段。研究第二轮的 finish.py 会用到各段 MP4，单独复合前在副本中把 archive/work/research/round2 的文件放回 research/round2，或先完整渲染各段。观看成片、核验成片和重建审阅页均无需恢复中间片段。archive/masters 保留历史调色和分镜对照。
