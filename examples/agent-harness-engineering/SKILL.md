---
name: agent-harness-engineering
description: >
  Agent Harness Engineering（Agent 执行框架工程）领域知识。涵盖 ETCLOVG 七层分类法
  （Execution, Tooling, Context, Lifecycle, Observability, Verification, Governance）、
  三个工程阶段（Prompt → Context → Harness）、约束绑定论点，以及 170+ 开源项目的生态分析。
  当讨论 Agent 系统架构、可靠性工程、生产部署、harness 设计、沙箱、上下文管理时使用此 Skill。
argument-hint: 用于 Agent 系统架构设计、可靠性优化、harness 层选型决策
allowed-tools: Read, Grep, Glob, Bash
---

# Agent Harness Engineering（Agent 执行框架工程）

## 概述

本文档蒸馏自 "Agent Harness Engineering: A Survey"（Li et al., 2026）综述论文。该论文
系统性梳理了 170+ 开源项目，提出 ETCLOVG 七层分类法，并论证了核心论点：**对于长周期任务，
执行框架（Harness）而非模型本身是真实世界 Agent 可靠性的主要约束**。

## 信源声明

- **A 级**（原书直接提取）：90% — 论文原文的概念、分类、数据、案例
- **B 级**（论文引用的学术文献）：5% — Liu et al.、Hong et al.、Packer et al. 等被引研究
- **C 级**（解读与组织）：5% — 章节重组、表述精简、中文翻译
- **D 级**（模型补充知识）：0%
- **编辑编译**：部分（将分散在各节的内容按主题重组）

## 核心原则

### 1. 约束绑定论点（Binding-Constraint Thesis）
对于长周期任务，执行框架（Harness）而非模型本身是真实世界 Agent 可靠性的主要约束。
- 仅修改 Harness 层可在编码基准上获得高达 10 倍提升（Bölük, 2026a）
- Terminal-Bench 2.0 从 52.8% 提升到 66.5%（+13.7pp），完全通过基础设施变更（Trivedy, 2026）
- Meta-Harness 在 Terminal-Bench-2 达 76.4%，超越所有手工方法（Lee et al., 2026）
- 这些 Harness-only 增益超过相同基准上典型的模型驱动改进（2-4pp）

### 2. 三个工程阶段演化
| 阶段 | 时期 | 核心问题 | 工程范围 |
|------|------|----------|----------|
| Prompt Engineering | 2022–2024 | "输入是什么？" | 优化单个文本输入 |
| Context Engineering | 2025 | "模型每步应看到什么信息？" | 管理多个信息流 |
| Harness Engineering | 2026+ | "需要设计什么治理、约束、反馈环？" | 七层整体 |

后一阶段包含前一阶段：Harness 工程包含 Context 工程，Context 工程包含 Prompt 工程。

### 3. ETCLOVG 七层分类法
| 层 | 职责 | 开源覆盖 |
|----|------|----------|
| **E** Execution & Sandbox | 在哪里执行、沙箱约束 | 密集 |
| **T** Tool Interface & Protocol | 工具描述、发现、调用 | 密集 |
| **C** Context & Memory Management | 短/中/长期记忆管理 | 中 |
| **L** Lifecycle & Orchestration | 控制流、单/多 Agent 编排 | 密集 |
| **O** Observability & Operations | 追踪、成本、可靠性信号 | 较薄 |
| **V** Verification & Evaluation | 评估、失败归因、回归反馈 | 密集 |
| **G** Governance & Security | 权限、身份、策略、审计 | 较薄 |

结构层（E/T/C/L）+ 控制层（O/V/G）。Observability 和 Governance 被提升为独立层，
而非生命周期钩子的副作用。

### 4. 沙箱的三重目的
1. **安全性** — LLM 生成代码不可审计、自主执行、提示注入使传统沙箱不够
2. **可复现性** — 快速重置执行状态到已知基线，对评估和训练至关重要
3. **活跃性** — 定义边界，Agent 可在其中自由行动，将权限从"逐动作"转为"会话配置"

Anthropic 数据：引入沙箱后，Claude Code 的权限提示减少了 84%，同时保持安全性。
沙箱同时是笼子和许可证，许可证方面才是使自主长周期执行成为可能的原因。

### 5. 上下文管理的核心挑战
- **二次方注意力成本** — 上下文长度加倍，计算和内存成本翻四倍
- **U 型注意力曲线** — 中间信息准确率比开头/结尾低 30%+（Liu et al., 2024）
- **Context Rot** — 200K 额定的模型在 50K 就可能明显下降（Hong et al., 2025）

上下文管理不是事后想法，每一个 token 取舍决定都直接影响 Agent 可靠性。

### 6. 上下文工程指导原则
找到最小的高信号 token 集合，在每一步最大化期望结果的概率。
- **渐进式披露** — 按需加载，而非预加载
- **压缩** — 移除已完成使命的 token
- **记忆检索** — 仅拉取与当前任务最相关的记录

### 7. KV 缓存设计三规则
1. **保持 prompt 前缀稳定** — 开头一个 token 变化会使后续所有缓存失效
2. **上下文仅追加** — 修改过去动作会破坏缓存重用
3. **确定性序列化** — JSON 键序不稳定会静默使缓存失效

Manus 团队经验：KV 缓存命中率是"生产阶段 AI Agent 最重要的单一指标"。缓存 token
$0.30/MTok vs 未缓存 $3.00/MTok（Claude Sonnet）。

### 8. 三层记忆架构
| 层级 | 时间跨度 | 典型技术 |
|------|----------|----------|
| 短期 | 单步/短序列 | 活跃上下文窗口 |
| 中期 | 会话内/跨次运行 | 结构化笔记、文件化规划 |
| 长期 | 跨会话/任务/实例 | 索引检索系统 |

### 9. 验证五阶段闭环
1. 任务和基准落地
2. 执行前就绪性验证
3. 受控执行和追踪捕获
4. 多层判断和失败归因
5. 持续回归和部署反馈

### 10. 治理的三层模型
- **模型层** — 护栏、内容过滤
- **系统层** — 网关、代理、权限模型
- **组织层** — 审计、合规、人在回路监督

### 11. 跨层权衡
- **成本-质量-速度三难** — 三者只能优化其二
- **能力-控制权衡** — 能力越强，越需要控制机制
- **Harness 耦合问题** — 改进一层可能影响其他层

## 关键工作流

### 系统设计：从问题到 Harness
1. 识别任务类型（编码/浏览/终端/计算机使用）
2. 选择 E 层沙箱类别（见 reference/sandboxing.md）
3. 设计 T 层工具协议和注册机制
4. 规划 C 层三层记忆策略
5. 构建 L 层控制流和编排逻辑
6. 添加 O/V/G 层控制回路

### 上下文工程工作流
1. 从最小可行 system prompt 开始
2. 实证识别失败模式
3. 针对性添加指令
4. 不预先枚举每个边缘情况（会臃肿 prompt）

### 验证闭环（V 层）
任务定义 → 执行前验证 → 受控执行 → 失败归因 → 回归反馈 → 更新 Harness

## 决策框架

### 沙箱类别选择
```
任务类型？
├── 通用工作负载 → 通用托管沙箱（Daytona/E2B/Modal）
├── GUI 自动化 → 计算机使用 Agent 基础设施（Anthropic ComputerUse/OSWorld）
├── 代码执行/评估 → 代码专用沙箱（Judge0/Code Interpreter）
├── 框架内运行 → 框架集成运行时（OpenHands）
├── 网页任务 → 浏览器评估环境（WebArena/BrowserGym）
├── 客户端轻量 → OS 级权限沙箱（bubblewrap/Seatbelt）
└── 抽象多后端 → 沙箱抽象层（SWE-ReX）
```

### 工具协议选择
| 需求 | 推荐协议 |
|------|----------|
| 模型直接调用函数 | Function Calling |
| Agent 动态发现能力 | MCP |
| 调用 REST 服务 | OpenAPI |
| Agent 间通信 | A2A |
| 仓库内编码约束 | AGENTS.md |

## 常见陷阱

- **过早优化** — 还未验证单节点可行就设计分布式
- **忽视网络分区** — 分布式系统中网络不可靠是常态，不是异常
- **缓存雪崩** — 给缓存 key 加随机 TTL，避免同时过期
- **热点数据** — 一致性哈希或单独的热点缓存层
- **过度分片** — 分片数应与机器数匹配，过多增加管理复杂度
- **prompt 前缀不稳** — 开头一个 token 变化使后续所有缓存失效
- **工具暴露过多** — "少而精"优于暴力暴露，减少 prompt 熵和规划分支

## 沉默性事实（作者未明说但重要的盲区）

- 论文未讨论商业生产系统的失败案例细节（多在工程博客，未学术化）
- 未量化治理层（G）的 ROI，仅定性描述
- 未讨论跨厂商 Harness 的互操作性（MCP/A2A 标准但仍早期）
- 未覆盖非英文/非 GitHub 可见生态（语料偏向英文开源）
- 未讨论 Harness 自身的可维护性技术债务

## 按需参考

- ETCLOVG 各层详细架构与代表项目 → [reference/etclovg-layers.md](reference/etclovg-layers.md)
- 沙箱分类与安全威胁 → [reference/sandboxing.md](reference/sandboxing.md)
- 上下文管理技术细节 → [reference/context-management.md](reference/context-management.md)
- 验证评估方法论 → [reference/verification.md](reference/verification.md)
- 开源项目生态全景 → [reference/ecosystem.md](reference/ecosystem.md)
- 开放问题与研究方向 → [reference/open-problems.md](reference/open-problems.md)
