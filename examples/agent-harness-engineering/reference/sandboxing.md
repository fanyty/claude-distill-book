# 沙箱分类与安全威胁模型

## 信源声明
- A 级（原书直接提取）：90%
- B 级（论文引用文献）：5%
- C 级（解读组织）：5%
- D 级（模型知识）：0%
- 编辑编译：部分（将 §3 的七类沙箱和威胁模型合并）

## 沙箱的三重目的

### 1. 安全性
Agent 时代的独特挑战：
- LLM 生成代码不可审计、不可预测，静态审查作为主要防御手段无效
- Agent 自主执行多步，动作执行时无人工干预
- 提示注入可将良性 Agent 重定向为沙箱定向攻击的载体
- 最近实证工作表明沙箱逃逸不是假设

### 2. 可复现性
长周期 Agent 任务和评估需要能够将执行状态重置到已知基线
- Docker 容器或 microVM 可按需销毁和重建
- 训练时单个任务可能在并行轨迹中重放数百次

### 3. 活跃性
无沙箱时，每个潜在风险动作都需要显式权限提示 → 用户放弃或批准一切
- 沙箱打破僵局：定义边界区域，Agent 在其中被授权自由行动
- **Anthropic 数据：引入沙箱后，Claude Code 的权限提示减少了 84%，同时保持安全性**
- 沙箱同时是笼子和许可证，许可证方面才是使自主长周期执行成为可能的原因

---

## 隔离技术轴

| 技术 | 代表实现 | 隔离强度 | 启动开销 |
|------|----------|----------|----------|
| 容器 | Docker、containerd | 中 | 低 |
| 用户空间内核 | gVisor | 中高 | 中 |
| microVM | Firecracker、Kata Containers | 高 | 中 |
| WebAssembly | Wasmtime、WasmEdge | 能力基 | 微秒级 |
| OS 原语 | bubblewrap、Seatbelt | 中 | 低 |
| 完整 VM | QEMU、VMware | 最高 | 高 |

**趋势：从内核容器隔离向专用内核 microVM 迁移** - LLM 生成代码的 syscall 模式不可预测。

---

## 七个沙箱类别详解

### 1. 通用托管沙箱
**用途**：任意工作负载，通过 API/SDK 暴露 OCI 镜像

**代表项目**：
- Daytona - 从开发者环境转向 Agent 沙箱，<90ms 冷启动
- E2B - Firecracker microVM 上构建
- Modal - 使用 gVisor，大规模自动扩展
- Northflank - 同时支持 Kata Containers、Firecracker、gVisor
- OpenSandbox - 阿里巴巴开源
- Docker Sandboxes - Docker 官方 microVM 产品

**设计模式收敛**：
- 默认临时语义，可选持久会话
- Python/TypeScript SDK 暴露 API
- 支持任意 OCI 镜像
- 按工作负载选择后端（无单一隔离原语适合所有威胁模型）

---

### 2. 计算机使用 Agent 基础设施
**用途**：Agent 通过模拟鼠标、键盘、屏幕观察与图形界面交互（而非 API/Shell）

**代表项目**：
- Anthropic ComputerUse - Claude 直接操作桌面环境
- CUA - 开源计算机使用 Agent 基础设施
- OSWorld - VM 环境，同时作为评估 Harness

**特点**：
- 打包完整/接近完整桌面环境（Xvfb + 窗口管理器 或 完整 VM）
- 向 Agent 暴露像素坐标和击键动作
- 动作空间比 API 类别大得多
- 可靠性依赖视觉落地
- 完整 OS 攻击面要求更强隔离（通常 microVM/full VM）
- 与通用沙箱相比：交易密度和启动延迟换取保真度

---

### 3. 代码专用沙箱
**用途**：轻量级环境，专为代码生成、评估、数据分析优化（而非通用 Shell 访问）

**代表项目**：
- Judge0 - 代码评估沙箱，最初为竞赛设计，广泛用作编码 Agent 评估管道组件
- OpenAI Code Interpreter - ChatGPT Advanced Data Analysis 底层的生产级沙箱化 Python 环境
- sandboxed.sh - 编码 Agent 的 Shell 沙箱
- langchain-sandbox - 使用 Pyodide（编译到 WebAssembly，在 Deno 运行时下执行）

**特点**：
- 预安装编译器和解释器
- 默认无状态请求级执行
- 优化高并发并行性
- **子趋势：从容器向 WebAssembly 迁移** - 能力基安全、确定执行、微秒级实例化，但受限的 Python 标准库和原生扩展支持

---

### 4. 框架集成运行时
**用途**：捆绑在更广泛 Agent 框架内的执行环境，而非独立沙箱产品

**代表项目**：
- OpenHands runtime - Docker 沙箱环境，集成 bash、IPython、Chromium 浏览器、API 服务器到单个镜像
- GoEX - 框架集成
- agent-infra-sandbox - 显式一体化设计，打包浏览器、Shell、文件系统、MCP、VSCode 到一个环境
- smolagents executor - smolagents 的执行器层

**特点**：
- 与框架的编排循环、工具注册表、prompt 约定一起交付
- 不能独立消费而不采用周围框架

---

### 5. 浏览器评估环境
**用途**：评估网页浏览 Agent 的基准环境

**代表项目**：
- WebArena - 真实网站副本
- VisualWebArena - 视觉网页任务
- BrowserGym - 浏览器自动化健身房
- WorkArena - ServiceNow 企业工作流

**特点**：
- 专门为评估设计，受控、可复现
- 通常作为基准而非通用沙箱使用

---

### 6. OS 级权限沙箱
**用途**：使用 OS 原语的轻量级隔离

**代表项目**：
- Anthropic sandbox-runtime
- Claude Code sandboxing
- IsolateGPT
- AgentBound
- 事务沙箱化

**特点**：
- 使用 bubblewrap、Seatbelt 等 OS 机制
- 比容器/microVM 轻量
- 适合客户端 Agent 工作流（NVIDIA 倡导）

---

### 7. 沙箱抽象层
**用途**：抽象底层隔离技术，提供统一接口

**代表项目**：
- SWE-ReX - SWE-agent Team
- SWE-agent
- K8s Agent Sandbox - Kubernetes SIG Apps
- R2E-Gym
- EnvScaler
- SandMLE
- SandboxEscapeBench
- CIBER

**特点**：
- 训练、评估、逃逸测试基础设施
- 抽象沙箱实现细节

---

## 威胁模型与沙箱逃逸

### Agent 特定威胁
| 威胁 | 描述 |
|------|------|
| 提示注入诱导逃逸 | 恶意用户提示 Agent 尝试突破沙箱 |
| LLM 生成的攻击代码 | Agent 自主编写利用代码 |
| 工具调用滥用 | 合法工具被用于恶意目的 |
| 状态持久化 | Agent 在重置之间留下后门 |
| 侧信道泄漏 | 通过时间、资源使用泄漏信息 |

### 评估逃逸的基准
- **SandboxEscapeBench** - Marchand et al. (2026)
- **CIBER** - Ba et al. (2026)

### 防御策略分层
1. **隔离层** - microVM/容器/OS 原语
2. **能力层** - 最小权限原则
3. **监控层** - 系统调用监控、异常检测
4. **策略层** - 声明式约束、生命周期钩子
5. **人在回路** - 高风险动作的人工审查
