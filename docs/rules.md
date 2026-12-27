# 统一规范入口

接手先读 [README](../README.md) 和[决策原文](history/decisions.md)中相关决定。按本次任务查下表，运行选取工具，对照输出核实是否漏选维度，再读对应原文。首批索引只覆盖代表性规则，未收录的已确认决定仍然有效。

| 职责 | 规范与依据 |
|---|---|
| 通用工作流 | [生产交接](studio/production.md)、[研究](research/research.md)、[质量改进与案例](studio/quality.md) |
| 原创实验世界 | [建设方向、职责与接入检查](visual/worlds.md) |
| 艺术指导 | [艺术品质、独立创作与三类审阅](research/art-research.md#艺术品质与独立艺术指导) |
| 工程研究与技术动画 | [跨层观察、证据范围与三种时间](visual/observation.md)、[工程结构、数据流与硬件行为](visual/engineering-views.md) |
| 系统教学 | [学习路径](teaching/learning-path.md)、[对象选择与预实验](teaching/objects.md)、[游戏的教学职责](visual/games.md)、[设计书](teaching/lesson.md)、[叙事](teaching/narrative.md)、[学习验证](teaching/assessment.md) |
| 学科与课程 | [GPU 入门](../courses/gpu/entry.md)、[深度](../courses/gpu/depth.md)、[课程专属索引](../courses/gpu/rules.json) |
| 表达与交付 | [教学方法](teaching/teaching.md)、[中文技术讲解](teaching/language.md)、[视觉语言](visual/visual-language.md)、[数学动画与抽象图形语言](visual/math-animation.md)、[动画与摄影](visual/motion.md)、[视听创作](visual/audiovisual.md)、[SDR 交付](studio/quality.md#sdr-001) |
| 信息设计 | [标题、字幕与技术信息](visual/information.md)、[课程目录](visual/information.md#目录与片内显示) |
| 作品与局部场景 | 查对应作品的设计书、制作记录和原始反馈。例如[水榭](../courses/gpu/research/film02/README.md) |

## 选取本次需要的规则

在仓库根目录运行。以下是选取示例，不占正式课程或集号。

~~~powershell
node tools/rules.mjs type=lesson course=gpu subject=architecture,math capability=derivation,zh-narration profile=sdr-001
node tools/rules.mjs type=lesson subject=math capability=derivation,zh-narration
node tools/rules.mjs type=art-study capability=miniature work=study scene=wide
~~~

作品类型 type 必填。学科 subject 和专业能力 capability 可以各选多项。课程 course、作品 work、场景 scene、交付配置 profile 按需声明。局部镜头必须同时指明作品。传入局部条件时保留仍适用的上层信息。新标识用小写英文、数字、连字符或下划线。工具允许扩展标识，无法发现所有拼写错误，须人工复核。

从[共享索引](rules.json)读取规则，选定课程时再合并该课程的 rules.json。课程专属条目必须声明相应 course。when 为空适用于全局，其他条件全部满足才命中，数组要求所列各项齐备。没有自动继承的学科、能力或作品类型。局部要求叠加后若与已有约束冲突，标出冲突依据并复核，禁止按加载顺序覆盖。

## 如何保留经验

每条长期规则分别写明适用条件 when、约束强度 level、核验方法 verify。另写唯一 id、具体要求 requirement、保护的价值 reason、依据 source、适用边界与例外 boundary、历史结果 evidence 和重评条件 review。按[质量改进](studio/quality.md)维护案例和复测。新增课程可在自己的目录中维护同格式索引。

| 强度 | 在适用范围内怎样执行 |
|---|---|
| 强制约束 | 核实满足情况，未满足时保留问题。人工核验也可以承担强制要求 |
| 默认方案 | 优先沿用，偏离时说明新方案如何保护原目标 |
| 艺术偏好 | 作为候选参考，结合具体作品取舍 |
| 研究假设 | 保留待验证问题和实验办法，不用于拒绝交付 |

个人偏好可以经明确决定成为局部强制要求。一次样片获认可只支持当次评价。扩大范围或提高强度前，回看原始意见、正反例和适用边界。工具列出候选要求，不执行内容审查或自动判定作品通过。

## 规范演进

核心原则由创作者确认。生产规范解决可重复的问题，经验库保存案例、失败条件和可复用的方法。独立实验可以挑战现有默认做法。新增强制项前先查能否合并已有要求、修正组件或只保留局部案例，说明缺少这项约束会造成的具体损害。明确要求可直接采用。

1. 共享组件优先复用技术能力。例如共用仿真事件和坐标映射，允许作品自己决定镜头、材质和构图。
2. 每项自动指标须能从 verify 追溯到 reason。若为了通过检查而增加无用字幕或多余镜头，应复查指标和误报。
3. Agent 可以主动在独立实验中挑战默认方案，保留原版对照，提出有证据的改进建议。
4. 普通工程实现可根据证据优化。更改创作者明确要求或核心原则，包括缩小适用范围、放松验收和停用，须先取得本人确认。索引未收录或强度标注有误时仍需遵守原决定。
5. 重要作品完成后，按[交付复盘](studio/review.md#交付复盘)检查教学、艺术、工程和规范对作品的实际影响。

### 从观察到退出

先在作品记录里保留观察与假设。需要跨任务追踪时再进入索引。state 记录使用阶段，level 独立记录强度。试验与候选仅供参考，不能成为交付条件。采用是现有条目的缺省状态。暂停与归档退出选取，保留原 id，在 history 写明原因、证据位置与恢复条件。恢复时重新审查范围、强度与授权。

出现反例、误报、频繁例外、要求冲突、作品雷同、试学结果相反、资料或技术变更时，重看原始目标。可保留、合并、缩小范围、降级、暂停或归档。时间本身不触发失效。

### 如何挑战默认方案

在原有研究记录里写清受影响的目标、原方案、替代方案、控制条件、可观察差异、反例、证据位置与建议。实验保持隔离，正式制作继续遵守已确认要求。扩大到其他作品时换作品复验，跨学科推广还需换学科，保留不适用的例子。证据不足时维持局部结论。

例如检验“技术标题应出现在哪里”，可保留相同章节名、旁白和推导，比较只在章节入口出现与推导中持续显示的版本。观察观众能否定位知识点、追踪发生变化的对象。再用几何变换与寄存器更新两种任务检验。此例尚未执行，TITLE-001 本身也没有要求常驻标题。

### 修改规范时的检查

运行 `node tools/rule-changes.mjs`，默认对照第 40 问提交 bfc07cc。工具比较 Git 基线和工作树中共享及各课程索引，包含当前作品没选到的条目。新增、删除或改变强制项的执行条件会返回非零。只补充证据、重评条件或历史时列出差异供复核。经确认变更后，在[决策原文](history/decisions.md)留据，再以已核实的提交哈希更新基线。可传哈希做临时对照。需要本机有对应 Git 历史。

这项检查不能判断授权真伪、正文含义和检查器实现是否改变，审阅变更时还要比对决策、规范正文和回归案例。
