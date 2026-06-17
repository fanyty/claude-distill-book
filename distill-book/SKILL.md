---
name: distill-book
description: >
  将 PDF 书籍蒸馏为 Claude Code Skill。支持工具书/思想书/叙事书/技能书四类原型分型，
  采用事实系统化四步法 + 信源分级，生成带 Fidelity Statement 的结构化 Skill 目录。
  内置双闸门质检脚本和价值贡献量化测试。当用户说"蒸馏这本书"、"把这个 PDF 变成 Skill"、
  "提取书中知识"时使用。
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# 书籍蒸馏 Skill

将 PDF 书籍蒸馏为一个结构化、可验证的 Claude Code Skill 目录。本 Skill 整合了
book-distill、daizhouchen/book-distiller、bookforge-ai、edgarmrueda-alt 等社区
优秀实践。

## 蒸馏流程（7 步）

### Step 1: 收集输入信息

向用户确认：
- **源路径**：PDF 文件或已转换的 Markdown 目录
- **Skill 名称**：英文，小写+连字符（如 `system-design-guide`）
- **安装位置**：
  - 全局：`~/.claude/skills/<name>/`（推荐）
  - 项目本地：`.claude/skills/<name>/`
- **是否多书合成**：如果是追加到已有 Skill，需做 overlap 分析

### Step 2: 解析源文件

```bash
# 优先 marker-pdf（保留结构和表格）
marker_single "$PDF_PATH" --output_dir /tmp/book-markdown

# 备选 pdfplumber（marker 不可用时）
python3 ${CLAUDE_SKILL_DIR}/scripts/pdf_to_md.py "$PDF_PATH" /tmp/book-markdown
```

### Step 3: 原型识别（关键新增）

阅读目录、前言、前 2-3 章，判定书籍原型，**不同原型采用不同提取策略和 SKILL.md 骨架**：

| 原型 | 特征 | 提取策略 | SKILL.md 骨架 |
|------|------|----------|---------------|
| **工具书** (Tool) | 教程、手册、参考 | 工作流 + 决策树 + 常见陷阱 | 概述/原则/工作流/决策/陷阱/参考 |
| **思想书** (Philosophy) | 哲学、理论、 manifesto | 核心论点 + 心智模型 + 反直觉洞察 | 概述/论点/模型/反思/参考 |
| **叙事书** (Narrative) | 传记、案例、故事 | 关键事件 + 决策点 + 教训 | 概述/时间线/决策/教训/参考 |
| **技能书** (Skill) | 实操、练习、方法论 | 步骤 + 检查点 + 反模式 | 概述/方法/步骤/检查点/反模式/参考 |

**特别提醒**：思想书**禁止**"4 周行动计划"——思想是内化不是执行。叙事书**禁止**抽象原则堆砌——保留具体情节。

### Step 4: 事实系统化四步法（关键新增）

对每章按以下四步提取，**避免挑选事实导致以偏概全**：

#### 4.1 维度分类（穷尽式提取）
收集五类事实，**包括沉默性事实**：
- **情节** - 发生了什么
- **言论** - 作者/人物说了什么
- **数据** - 数字、统计、引用
- **结构** - 组织方式、分类框架
- **沉默** - 作者没说什么、避开了什么、盲区在哪里（**最重要，揭示作者局限**）

#### 4.2 模式识别
跨章节找重复出现的模式、对比、因果链。

#### 4.3 跨维度交织
将不同维度的事实交叉验证：言论是否与情节一致？数据是否支持结构？

#### 4.4 可视化
用表格、决策树、时间线呈现交织结果。

### Step 5: 信源分级（关键新增）

每条知识标注信源等级，**产出文件头部声明信源构成**：

| 等级 | 来源 | 置信度 |
|------|------|--------|
| **A** | 原书直接引用 | 高 |
| **B** | 学术文献/论文 | 高 |
| **C** | 书评/二手解读 | 中 |
| **D** | 模型补充知识 | 低（需标注） |

**Fidelity Statement 模板**（放在 SKILL.md 概述之后）：
```markdown
## 信源声明
- A 级（原书直接提取）：XX%
- B 级（学术补充）：XX%
- C 级（解读）：XX%
- D 级（模型知识）：XX%
- 编辑编译：全部 / 部分
```

### Step 6: 结构化决策点（关键新增）

根据书籍规模和内容，决定输出结构：

```
书籍 < 10 章 且 主题单一？
├── 是 → 单一 SKILL.md + reference/chXX.md
└── 否 → 评估以下决策：
    ├── 主题跨多个子领域？ → router + modules/ 结构
    │   （SKILL.md 只做索引路由，每个子领域一个 module）
    ├── 多个独立情境集合？ → 拆分为多个 standalone skills
    └── 单一深框架？ → 单 SKILL.md + 多层 reference/
```

**多书合成时做 overlap 分析**：
- Unique（独有）→ 保留
- Complementary（互补）→ 合并
- Redundant（冗余）→ 去重保留最佳表述

### Step 7: 生成 SKILL.md + reference/

**SKILL.md 严格 < 500 行**，骨架按原型选择（见 Step 3）。frontmatter 加 `argument-hint`：
```yaml
---
name: <skill-name>
description: >
  <2-3 句话描述领域知识和使用场景。列出关键概念名称，便于匹配触发。>
argument-hint: <可选：使用提示>
allowed-tools: Read, Write, Bash, Grep, Glob
---
```

**reference/ 按章节或主题拆分**：
```
reference/
├── ch01-[主题].md
├── ch02-[主题].md
└── ...
```

每个 reference 文件头部加 Fidelity Statement。

### Step 8: 双闸门质检（关键新增）

```bash
# 闸门 1：结构与硬红线检查
python3 ${CLAUDE_SKILL_DIR}/scripts/quality_check.py <skill-dir>

# 闸门 2：价值贡献量化测试
python3 ${CLAUDE_SKILL_DIR}/scripts/eval_skill.py <skill-dir> --prompts <test-prompts.json>
```

**两闸都过才算合格**。任一闸门失败需回炉修改。

### Step 9: 安装与验证

```bash
cp -r <skill-dir> ~/.claude/skills/
```

验证：
1. Skill 被识别（`What skills are available?`）
2. 用 3 个不同深度问题测试
3. 价值贡献 delta ≥ +30 才算合格（见 Step 8 闸门 2）

## 增量蒸馏（多书合成）

1. 读取新资料
2. 按原型识别 + 事实系统化提取
3. **做 overlap 分析**：Unique/Complementary/Redundant
4. 合并更新 SKILL.md（核心原则部分）
5. 新增 reference/ 文件，避免冗余
6. 更新 Fidelity Statement 的信源比例
7. 重跑双闸门质检

## 质量检查清单（可执行版）

- [ ] SKILL.md < 500 行
- [ ] description 含关键概念名称
- [ ] frontmatter 含 `allowed-tools` 和 `argument-hint`
- [ ] 已识别原型并采用对应骨架
- [ ] 每章提取含五类事实（含沉默性事实）
- [ ] Fidelity Statement 信源比例已声明
- [ ] `quality_check.py` 闸门 1 通过
- [ ] `eval_skill.py` 闸门 2 通过（delta ≥ +30）
- [ ] 实测 3 个不同深度问题
