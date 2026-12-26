# 制作入口

先读 README 的当前阶段和 docs/rules.md。检查 git 状态，保护创作者改动。按作品加载适用规范，不要求通读历史提案。原始决策保存在 docs/decisions.md，已确认核心要求不能自行修改。历史研究与正式作品分开。

- GPU 正式课程从 courses/gpu/curriculum/README.md 进入。按集读取 videos.json、knowledge.json 的相关目标和 requires、references/library.json 与实际原件。进入画面之前完成该集教学设计，审片前不能标 reviewed。第一单元见 curriculum/unit1.md。
- 选规则示例 `node tools/rules.mjs type=lesson course=gpu subject=architecture capability=zh-narration`。讲稿检查只对适用范围生效，词汇归属 courses/gpu/terms.json。专业标题、无固定开场、自然说明前置和回归、保留准确条件、允许字幕强化。禁用旧版装饰性顶线与角标。
- 生产检查见 docs/operations.md。原件位于同级 Raw，保护原始输入、正式母版与实测证据。不能清空 out、assets、Raw 或 .runtime。复测写副本。网络配音许可限此前已明确授权的文本。
- 教学内容在 courses 下独立组织。通用计时、媒体与检查逻辑放 tools，实验实现保留在各自研究工程。新内容按需建目录。旧 TechVideo 保持封存。
