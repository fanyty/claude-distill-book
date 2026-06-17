# 开源项目生态全景

## 信源声明
- A 级（原书直接提取）：90%
- B 级（项目文档/仓库）：5%
- C 级（解读组织）：5%
- D 级（模型知识）：0%
- 编辑编译：部分（将 §2.5–§2.9 和各层代表项目合并）

## 170+ 项目映射概览

论文系统地映射了 170+ 公开记录的 Agent Harness 制品，构建了目前最大的开源 Agent Harness 语料库。

### 生态分布

| ETCLOVG 层 | 开源覆盖 | 说明 |
|------------|----------|------|
| E - Execution | 密集 | 编码、网页、终端、计算机使用都需要可运行环境 |
| T - Tooling | 密集 | 工具契约是基础 |
| C - Context | 中 | 多在框架内，少独立组件 |
| L - Lifecycle | 密集 | 控制流和编排是核心 |
| O - Observability | 较薄 | 多在商业平台 |
| V - Verification | 密集 | 可重复评估是先决条件 |
| G - Governance | 较薄 | 多在商业平台 |

**趋势：跨层项目越来越常见 - 最完整的系统结合沙箱、工具协议、编排、追踪、评估和权限控制。**

---

## 项目收集流程

### 四个源流
1. **先前综述和基准论文**
2. **可复现的 GitHub 搜索** - 名称、描述、README、主题、Stars、新近度、归档状态
3. **精选项目列表和包注册中心**
4. **公司工程博客或发布说明** - 引入 Harness 级机制

### 包含/排除标准
**包含条件**：
- 公开记录
- 实现或指定具体的 Harness 级机制
- 可用证据足以分配至少一个 ETCLOVG 层

**排除**：
- 简单聊天机器人演示
- Prompt 包
- 薄模型客户端包装器
- 无 Agent 运行时的静态数据集/排行榜
- 非 Agent 面向的通用基础设施组件

---

## 各层代表项目精选

### E 层代表
| 类别 | 项目 |
|------|------|
| 通用托管 | Daytona、E2B、Modal、Northflank、OpenSandbox、Docker Sandboxes |
| 计算机使用 | Anthropic ComputerUse、CUA、OSWorld |
| 代码专用 | Judge0、OpenAI Code Interpreter、sandboxed.sh、langchain-sandbox |
| 框架集成 | OpenHands、GoEX、agent-infra-sandbox、smolagents executors |
| 浏览器评估 | WebArena、VisualWebArena、BrowserGym、WorkArena |
| OS 权限 | Anthropic sandbox-runtime、IsolateGPT、AgentBound |
| 抽象层 | SWE-ReX、SWE-agent、K8s Agent Sandbox、SandboxEscapeBench、CIBER |

### T 层代表
| 类型 | 项目 |
|------|------|
| 协议标准 | MCP、A2A、ACP/ANP |
| 工具发现 | EASYTOOL、AnyTool、CRAFT、MCP-Zero、ToolRet、ToolRegistry |
| 技能路由 | SkillRouter、SkillRet |
| 框架 | LangChain、Semantic Kernel、smolagents |

### C 层代表
| 层级 | 项目 |
|------|------|
| 短期 | Effective Context Engineering、Manus Context Engineering、Context-Space |
| 中期 | Structured Note-Taking、planning-with-files、Trellis、Claude-Mem、Everything-Claude-Code |
| 长期 | MemGPT、Generative Agents、MemoryBank、Mem0、A-MEM、Honcho、CQ、Hindsight |
| 长周期 | Context Compaction、Smart Context Compaction |
| 基准 | MemBench、MemoryArena、Incremental Memory Evaluation |

### L 层代表
| 模式 | 项目 |
|------|------|
| 单 Agent | ReAct 风格循环框架 |
| 多 Agent | CAMEL、ChatDev、MetaGPT、Mixture-of-Agents |
| 端到端 | Issue → PR 流水线 |

### O 层代表
- Langfuse
- Arize Phoenix
- OpenLLMetry
- Agent 特定运维平台

### V 层代表
| 类型 | 项目 |
|------|------|
| 软件工程 | SWE-bench |
| 网页 | WebArena、BrowserGym |
| 企业 | WorkArena |
| 通用 | GAIA、AgentBench |
| 终端 | Terminal-Bench |

### G 层代表
- 权限引擎
- Gateways
- 审计管道
- Constitutions

---

## 实践与研究的差距

| 方面 | 实践 | 研究 |
|------|------|------|
| 可观察性 | 生产系统有完整的 Langfuse/OpenTelemetry 栈 | 多数论文不讨论可观察性 |
| 治理 | 权限引擎、审计管道是标准 | 治理常被简化为"安全"子部分 |
| 跨层交互 | 最完整的系统是七层都有 | 研究常聚焦单层优化 |

---

## 公司工程博客资源

### OpenAI
- "Harness Engineering" 框架 (2026)
- 小团队在五个月内生产近百万行代码，无需手动编写生产代码

### Anthropic
- Claude Code 沙箱化 (2025)
- 有效 Harness 指南 (2025)
- 上下文管理发布 (2025)
- 计算机使用基础设施 (2024)
- MCP 协议 (2024)

### LangChain
- DeepAgents (2026) - Terminal-Bench 2.0 从 52.8% 到 66.5%
- 各种框架级 Harness 机制
