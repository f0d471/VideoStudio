# 原始资料和工程登记

资料存放在仓库外的 [GPU_Architecture](../../../../Raw/AI_Infra/GPU_Architecture)。原目录 README 的集号只适用于封存的 TechVideo。新课程由 [library.json](library.json) 记录相对路径、长度、SHA-256 及新增 URL，知识表 reading 和 supplement 反查资料。[public.tsv](public.tsv) 为本次获取清单。原有 45 份资料保留原文件名，来源信息参见[原目录说明](../../../../Raw/AI_Infra/GPU_Architecture/README.md)。另索引七个 Vortex 文件。原件不随 Git 分发，公开可读与允许整页转载分别核查。网页离线仅保存响应正文，外链图片、脚本和公式需在制作时复查。

## 研究取舍

| 来源 | 可支撑的判断 | 需要另外取得的证据 |
|---|---|---|
| NVIDIA CUDA §1.1、§1.2，vector.cu | 处理器设计倾向、逻辑分工和执行主体 | 具体芯片受限于什么、实际是否加速 |
| OSTEP 26、CMU 15-210 Ch.2 §3、Computation Structures §11.1 | 读改写、工作量与跨度、延迟与吞吐的定义 | 真实调度时序。第一单元手算采用固定轮次 |
| MIT 18.06、Mathematics for Machine Learning、PyTorch ReLU 与 Linear | 对应元素、线性组合与逐项激活有不同数据依赖 | 调用落到哪些设备内核需保留运行记录 |
| C N1570、RV32I、LLVM、MLIR、NVPTX、PTX | 区分语言语义、目标架构、虚拟指令与具体编译结果 | 固定工具链，用同一个例子导出文件和指令 |
| Vulkan、投影讲解、Fermi 至 Ada、[NVIDIA Tesla 原论文入口](https://research.nvidia.com/publication/2008-04_nvidia-tesla-unified-graphics-and-computing-architecture) | 采样覆盖、视角变换与可编程执行的不同层次 | 引擎约定、早期历史与实现须另核，Tesla 仅在线摘要 |
| Roofline、性能分析指南、Triton、CUTLASS | 上界、数据复用和分块次序 | 计数器与同输入性能分布，区分不同存储边界 |
| Vortex 论文与 eec98f0 源码 | 论文图 5 的取指安排、当前记分牌 inuse_table 和 operands_ready、FIFO 逻辑 | 论文图不能证明当前配置的执行，仍需指令、编译选项、仿真和波形 |
| Transformer、FlashAttention、FA3、PagedAttention、NCCL | 数学公式、分块、驻留与通信需求 | 真实执行版本、模型形状、多卡拓扑和机器记录 |

旧 CUDA C++ 指南 13.4、最佳实践和编译驱动文档 13.5、PTX 8.5 均保留。新 PTX 页面标题为 9.5。新资料含 CUDA Samples v12.5、PyTorch v2.5.1 Linear 源码、2.16 文档、vLLM v0.6.4 块管理器和 FlashAttention v2.7.4.post1 接口。它们是跨版本选材，不能拼成一份实测调用栈。网页路径随版本漂移时先比较哈希再更新。Roofline 两次获取的 SHA-256 相同，两个入口共享同一份原件。

## 本地复现

1. 在仓库根目录用 PowerShell 7 执行 `pwsh -File courses/gpu/references/fetch.ps1` 补缺。脚本只下载公开资料，不执行源码。本机需要 curl、Poppler。下载发生版本变化时保留旧件，另行审核。旧资料和声音需从原始存档恢复。
2. Vortex 上游 https://github.com/vortexgpgpu/vortex ，固定提交和五个直接子模块见 [vortex.json](vortex.json)。本次在既有工作树执行 `git submodule update --init --depth 1 --jobs 3`，逐一核对 HEAD 与父仓库 gitlink。未运行完整构建、驱动、递归依赖或整机仿真。
3. Python 3.12 执行 `python -B courses/gpu/references/check.py`，核查内容、Git 固定版本、已录配音、CPU 对照与历史测量。支持 GPU_RAW 指定校验目录。执行 `python -B courses/gpu/curriculum/atlas.py` 重建本机地图。
4. 实验对象按证据分开登记。第三轮体素和归约已有历史实测，第一单元 CPU 参考程序本轮运行过。Triton、PyTorch、vLLM、FlashAttention 目前保存选段，LLVM、MLIR、CUTLASS、Ramulator、NCCL 以文档或依赖为主。Accel-Sim 是将来候选。未下载模型权重，未部署训练或推理环境。

## 覆盖口径

资料库完整性检查只证实文件存在且内容与登记一致。findings 是选材判断，needs 是迁移任务，reviews 记录纳入依据。专题规划的纳入只表示有理由教学。其余候选在地图底部可反查。制作每集时逐段核对原文、许可证、实验和范围，标出需深入、已讲、延期或超纲部分。最终视频审过才赋时间码。当前没有对所有教材和手册逐页审读的声明。
