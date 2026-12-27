# 工具索引

所有命令从仓库根目录运行。Node 工具直接读取本地文件。doctor.ps1 检查公共命令和基础回归。

| 任务 | 实现与说明 |
|---|---|
| 选取与变更规范 | rules.mjs、rule-changes.mjs · [适用范围与历史基线](../docs/rules.md) |
| 课程与学习路径 | course.mjs、roadmap.mjs、lesson.mjs、dimensions.mjs、progression.mjs · [学习路径](../docs/teaching/learning-path.md) |
| 研究和试学 | research.mjs、trials.mjs · [学习验证](../docs/teaching/assessment.md) |
| 旁白与录音 | language.mjs、voice_asset.py · [语言审阅](../docs/teaching/language.md) |
| 制作与复验 | production.mjs、review.mjs、records.mjs · [交付检查](../docs/studio/review.md) |
| 色彩与编码 | sdr709.py、test_sdr709.py · [SDR 配置](../docs/studio/quality.md#sdr-001) |

课程工具显式接收 courses/<id> 路径。需要真实素材、渲染环境或课程样例的检查由模块自行运行。规则差异检查需要完整 Git 历史。

运行 `node tools/gallery.mjs` 扫描 out/<id> 下的 lessons 和 research，验证页面静态资源并重建本机索引。
