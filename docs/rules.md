# 统一规范入口

接手先读 [README](../README.md) 和[决策原文](decisions.md)中相关决定。按本次任务查下表，运行选取工具，对照输出核实是否漏选维度，再读对应原文。首批索引只覆盖代表性规则，未收录的已确认决定仍然有效。

| 职责 | 规范与依据 |
|---|---|
| 通用工作流 | [生产交接](production.md)、[研究](research.md)、[质量改进与案例](quality.md) |
| 系统教学 | [学习路径](learning-path.md)、[设计书](lesson.md)、[叙事](narrative.md)、[学习验证](assessment.md) |
| 学科与课程 | [GPU 入门](../courses/gpu/entry.md)、[深度](../courses/gpu/depth.md)、[课程专属索引](../courses/gpu/rules.json) |
| 表达与交付 | [教学方法](teaching.md)、[视觉语言](visual-language.md)、[动画与摄影](motion.md)、[SDR 交付](quality.md#sdr-001) |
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

每条长期规则分别写明适用条件 when、约束强度 level、核验方法 verify。另写唯一 id、具体要求 requirement、保护的价值 reason、依据 source、适用边界与例外 boundary、历史结果 evidence 和重评条件 review。按[质量改进](quality.md)维护案例和复测。新增课程可在自己的目录中维护同格式索引。

| 强度 | 在适用范围内怎样执行 |
|---|---|
| 强制约束 | 核实满足情况，未满足时保留问题。人工核验也可以承担强制要求 |
| 默认方案 | 优先沿用，偏离时说明新方案如何保护原目标 |
| 艺术偏好 | 作为候选参考，结合具体作品取舍 |
| 研究假设 | 保留待验证问题和实验办法，不用于拒绝交付 |

个人偏好可以经明确决定成为局部强制要求。一次样片获认可只支持当次评价。扩大范围或提高强度前，回看原始意见、正反例和适用边界。工具列出候选要求，不执行内容审查或自动判定作品通过。
