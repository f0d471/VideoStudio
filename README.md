# VideoStudio

VideoStudio 是一套可按作品组合的通用视频制作工作流。制作团队用它组织研究、设计镜头、安排声音与动画、核对修改影响，并保留交付依据。每部作品自行选择画风、叙事结构和渲染工具。

## 从一个镜头开始

1. 写清观众需要看到什么变化，列出可核对的原件、模型或记录。[研究方法](docs/research/research-loop.md)
2. 选取适用的[制作规范](docs/rules.md)，确定作品目标、镜头和验收方式。[协作流程](docs/studio/workflow.md)
3. 先做关键镜头和动态分镜，再按同一时间轴制作画面、旁白与声音。[制作接口](docs/studio/production.md) · [视听设计](docs/visual/audiovisual.md)
4. 复验变更影响的下游任务，检查实际输出并记录未通过项。[审阅与交付](docs/studio/review.md)

## 本地检查

在仓库根目录运行。通用检查使用 Node.js 24、PowerShell 7、Git 和 FFmpeg（含 ffprobe）。只运行规则选择和单元测试时，安装 Node.js 即可。

~~~powershell
node tools/rules.mjs type=art-study profile=sdr-001
node --test tools/*.test.mjs
pwsh -NoProfile -File tools/doctor.ps1
~~~

本机已有审阅页时，运行 `node tools/gallery.mjs`。打开 `out/index.html` 即可按内容模块浏览作品。

## 目录

| 位置 | 职责 |
|---|---|
| [docs](docs/README.md) | 规范、制作方法、教学与视觉设计、研究和决策记录 |
| [tools](tools/README.md) | 规则选择、任务依赖、技术与媒体检查 |
| [courses](courses/README.md) | 独立内容模块，按需接入 |
| assets | 本机制作输入和授权素材 |
| out | 本机审阅片、研究成果与交付证据 |
| .runtime | 本机依赖、缓存和恢复副本 |

Git 保存制作源和可追踪记录。大型媒体与本机环境分开管理。新检出时按所选模块的说明恢复输入与输出。
