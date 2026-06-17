# 示例：如何使用增强版 distill-book

## 完整工作流（含双闸门质检）

### 1. 转换 PDF

```bash
pip install marker-pdf
marker_single ~/Downloads/Book.pdf --output_dir /tmp/book-md
```

### 2. 在 Claude Code 中蒸馏

```
/distill-book

> 请蒸馏 /tmp/book-md 为 skill，名称为 my-domain
```

Claude 会按 7 步流程执行：
1. 收集输入信息
2. 解析源文件
3. **原型识别**（判定工具书/思想书/叙事书/技能书）
4. **事实系统化四步法**（维度分类→模式识别→跨维度交织→可视化）
5. **信源分级**（A/B/C/D 四级 + Fidelity Statement）
6. **结构化决策**（单文件 vs router+modules）
7. 生成 SKILL.md + reference/

### 3. 双闸门质检

```bash
# 闸门 1：结构检查
python3 ~/.claude/skills/distill-book/scripts/quality_check.py ~/.claude/skills/my-domain

# 闸门 2：价值贡献测试
python3 ~/.claude/skills/distill-book/scripts/eval_skill.py ~/.claude/skills/my-domain --generate-templates
# 编辑 eval_templates.json，填入基线和 skill 回答及打分
python3 ~/.claude/skills/distill-book/scripts/eval_skill.py ~/.claude/skills/my-domain --eval ~/.claude/skills/my-domain/eval_templates.json
```

**两闸都过才算合格**：
- 闸门 1：检查行数、frontmatter、禁词、章节完整性、引用一致性
- 闸门 2：价值贡献 delta ≥ +30

## 四种原型对应的 SKILL.md 骨架

### 工具书（Tool）
```markdown
# [领域]
## 概述
## 核心原则（5-10 条）
## 关键工作流（3-5 个）
## 决策框架
## 常见陷阱
## 按需参考
```

### 思想书（Philosophy）
```markdown
# [思想体系]
## 概述
## 核心论点
## 心智模型
## 反直觉洞察
## 反思与边界
## 按需参考
```

### 叙事书（Narrative）
```markdown
# [故事/传记]
## 概述
## 关键时间线
## 决策点分析
## 教训与启示
## 按需参考
```

### 技能书（Skill）
```markdown
# [技能领域]
## 概述
## 方法论
## 步骤详解
## 检查点
## 反模式
## 按需参考
```

## Fidelity Statement 示例

每个 reference 文件头部应包含：

```markdown
# [章节标题]

## 信源声明
- A 级（原书直接提取）：85%
- B 级（学术补充）：10%
- C 级（解读）：5%
- D 级（模型知识）：0%
- 编辑编译：部分（将分散章节重新组织）
```

## 增量蒸馏示例

追加第二本书到已有 Skill 时，做 overlap 分析：

```
新书内容  ∩  已有 Skill
├── Unique（独有）→ 新增 reference/ 文件
├── Complementary（互补）→ 合并到已有 reference/
└── Redundant（冗余）→ 去重，保留更精确表述
```

## 质量达标线

| 闸门 | 标准 | 失败处理 |
|------|------|----------|
| 闸门 1 结构 | 无错误，警告可接受 | 修复禁词、补章节、修引用 |
| 闸门 2 价值 | delta ≥ +30 | 回炉：加深提取、补沉默性事实 |
