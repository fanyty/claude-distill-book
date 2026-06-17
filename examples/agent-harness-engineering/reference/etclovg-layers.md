# ETCLOVG 七层详细架构

## 信源声明
- A 级（原书直接提取）：90%
- B 级（论文引用文献）：5%
- C 级（解读组织）：5%
- D 级（模型知识）：0%
- 编辑编译：部分（按七层重组论文 §3–§9 内容）

## E - Execution Environment & Sandbox（执行环境与沙箱）

### 范围与概念
执行环境指 Agent 动作实际执行的基础设施层。沙箱在 Agent 时代有三重目的：
1. **安全性** - 防御不可预测的 LLM 生成代码
2. **可复现性** - 快速重置到已知基线
3. **活跃性** - 定义自由行动边界，减少权限提示

### 七个沙箱类别

| 类别 | 代表项目 | 隔离技术 | 特点 |
|------|----------|----------|------|
| 通用托管沙箱 | Daytona、E2B、Modal、Northflank、Docker Sandboxes | microVM、gVisor、Kata Containers | 任意 OCI 镜像、API/SDK |
| 计算机使用 Agent | Anthropic ComputerUse、CUA、OSWorld | 完整 VM/桌面 | 鼠标/键盘/像素操作 |
| 代码专用沙箱 | Judge0、OpenAI Code Interpreter、sandboxed.sh | WebAssembly、容器 | 编译器/解释器预安装 |
| 框架集成运行时 | OpenHands、GoEX、agent-infra-sandbox | Docker | 与框架捆绑、不可独立使用 |
| 浏览器评估环境 | WebArena、VisualWebArena、BrowserGym、WorkArena | 浏览器自动化 | 评估基准 |
| OS 级权限沙箱 | Anthropic sandbox-runtime、IsolateGPT、AgentBound | bubblewrap、Seatbelt | OS 原语 |
| 沙箱抽象层 | SWE-ReX、SWE-agent、K8s Agent Sandbox | 抽象接口 | 训练、评估、逃逸测试 |

### 部署模式
- **Ephemeral-by-default（默认临时）** - 用完即毁，可选持久会话
- **按工作负载选择后端** - 没有单一隔离原语适合所有威胁模型
- **从容器向 microVM 迁移趋势** - LLM 生成代码的 syscall 模式不可预测

---

## T - Tool Interface & Protocol（工具接口与协议）

### 协议与接口标准

| 协议 | 边界 | 有线格式 | 类型化 | 运行时发现 | 长运行 |
|------|------|----------|--------|------------|--------|
| Function Calling | Model ↔ Function | JSON | ✓ | ✗ | ✗ |
| MCP | Agent ↔ Capability | JSON-RPC | ✓ | ✓ | ✗ |
| OpenAPI | Agent ↔ Service | HTTP | ✓ | ✗ | ✓ |
| A2A | Agent ↔ Agent | JSON-RPC | ✓ | ✓ | ✓ |
| AGENTS.md | Agent ↔ Repo | Markdown | ✗ | ✓ | ✗ |

### 工具描述、发现与选择
- **"少而精的工具"往往优于暴力暴露** - 减少 prompt 熵和规划分支
- **发现管道必须自适应** - 静态全局工具列表无法扩展到快速演进的仓库
- **工具→技能扩展** - SkillRouter、SkillRet 研究从大型重叠库中检索正确技能

### 工具增强训练与集成
- Toolformer → Gorilla/ToolLLM → ToolkenGPT/CREATOR
- **工具能力由三因素共同决定**：预训练/微调信号 + 接口 schema 质量 + 运行时选择策略
- 仅改进一个组件收益有限

---

## C - Context & Memory Management（上下文与记忆管理）

参见 [context-management.md](context-management.md) 详细内容。

---

## L - Lifecycle & Orchestration（生命周期与编排）

### 生命周期状态管理
- 状态管理自然属于 Lifecycle & Orchestration 层，与读写它的执行流相邻

### 单 Agent 内循环
- Observe-Think-Act 循环
- 状态检查点与恢复机制

### 多 Agent 编排模式
- CAMEL（角色扮演对话）
- ChatDev/MetaGPT（软件开发组织）
- Mixture-of-Agents（分层聚合）

### 完整生命周期流水线
- 从 Issue 到 Pull Request 的端到端流程
- 代码审查、测试、合并的自动化

---

## O - Observability & Operations（可观察性与运维）

### 追踪与监控平台
- **Langfuse** - LLM 应用可观察性
- **Arize Phoenix** - LLM 评估与监控
- **OpenLLMetry** - OpenTelemetry for LLMs

### Agent 特定运维平台
- 成本追踪与优化
- 可靠性工程
- 统一可观察性方向

### 成本追踪与优化
- KV 缓存命中率是生产阶段最重要的指标之一
- Manus 团队：缓存 token $0.30/MTok vs 未缓存 $3.00/MTok（Claude Sonnet）

---

## V - Verification & Evaluation（验证与评估）

参见 [verification.md](verification.md) 详细内容。

---

## G - Governance & Security（治理与安全）

### 权限模型与身份管理
- 权限从逐动作转为会话配置
- 能力基安全（WebAssembly）
- Gateways、Proxies

### 生命周期钩子
- 前置/后置执行钩子
- 策略执行点

### 组件强化
- 输入验证
- 输出过滤
- 资源限制

### 声明式章程
- Constitutions 定义行为边界
- 策略即代码

### 审计基础设施
- 操作日志
- 追踪保留
- 合规报告

### 在 Agent 安全格局中定位治理
- 模型层（guardrails、内容过滤）
- 系统层（网关、代理、权限）
- 组织层（审计、合规、人在回路）
