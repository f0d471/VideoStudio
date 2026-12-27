# GPU 体系结构

[入门要求](entry.md) · [学习深度](depth.md) · [课程地图](curriculum/README.md) · [第一单元](curriculum/unit1.md) · [原始资料](references/README.md) · [制作与恢复](operations.md)

## 课程目标

以 GPU 体系结构为主线，培养能跨架构开展研究的计算机体系结构研究者。学习者只需能读懂简单的 C 或 Python 程序，具体见[入门边界](entry.md)。课程从真实的软件需求出发，教学习者比较 GPU、CPU、向量处理器和专用加速器等方案，解释选择的依据，并通过实验开展软硬件协同优化与创新研究。

课程以 vLLM、Vortex 等大型开源项目为候选工程对象，培养学习者从需求独立推导、设计、实现、评价和改进体系结构的能力。按[四种视角](depth.md#体系结构专题的验收)组织专题。可以从零推演一个部件的设计，再用真实结构和程序执行证据检验推演。现阶段不要求每位学习者从零完成整套工程。

长期保留两个工程研究方向。

- **面向 AI 和高性能计算的通用并行处理器**。从算法的并行性、数据复用和通信需求推导计算与存储结构，结合编译器和运行时优化实际程序。
- **兼具图形与通用计算能力的 GPU**。从图形渲染和通用计算的不同需求出发，设计专用图形单元与可编程执行资源，验证两类工作负载如何使用同一套硬件。

以 GPU 体系结构为中心，系统学习算法、AI 计算基础设施、编译器和数字 IC 设计。各领域都要建立连贯的理论和应用基础。凡是直接影响 GPU 设计、程序执行或软硬件协同优化的知识，尽可能深入到实现和研究。具体见[学习深度与验收](depth.md)。数字 IC 后端和大模型云端服务不在本课程范围内。

## 当前作品

| 课程 | 作品工程 | 本机审阅 |
|---|---|---|
| 01 | [计算任务与处理器](lessons/ep01/README.md) | [章节播放](../../out/gpu/lessons/ep01/index.html) |
| 02 | [体素与表面](lessons/ep02/README.md) | [章节播放](../../out/gpu/lessons/ep02/index.html) |

两集均已导出，保留独立审阅环节。[排课记录](videos.json) 的 planned 表示尚未登记通过。制作进度、审阅结论、学习者表现分别记录。[本机课程地图](../../out/gpu/atlas.html) 可按目标查询。

## 教学与研究

从真实软件任务追踪到程序、执行记录和硬件设计。每集需要给出能独立验收的学习成果。片内讲清实验条件、推导和结论，课外实践可选。

- [第一轮](research/round1.md)研究矩阵运算、教学方法和美术表现。[样片与图版](../../out/gpu/research/round1/index.html)
- [第二轮](research/round2.md)用水榭的屋檐展示变换、乘加与硬件实验。[制作工程](research/film02/README.md) · [审阅](../../out/gpu/research/round2/index.html)
- [第三轮](research/round3.md)对照工厂、体素和并行计算的多种表达。[制作工程](research/film03/README.md) · [审阅](../../out/gpu/research/round3/index.html)

研究样片单独编号。课程专属要求见 [rules.json](rules.json) 和 [terms.json](terms.json)。examples 存放教学设计、语言和审阅样例，tests 用真实课程数据做回归。本机链接需要已生成的媒体。
