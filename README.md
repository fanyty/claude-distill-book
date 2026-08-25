

# claude-distill-book

将 PDF 书籍蒸馏为 [Claude Code](https://code.claude.com/) Skill 的元技能（meta-skill）。

## 特性

- **四类原型分型** — 工具书 / 思想书 / 叙事书 / 技能书，每类不同提取策略和 SKILL.md 骨架
- **事实系统化四步法** — 维度分类 → 模式识别 → 跨维度交织 → 可视化
- **信源分级（A/B/C/D）+ Fidelity Statement** — 每个产出文件声明信源构成
- **双闸门质检**
  - 闸门 1：`scripts/quality_check.py` 结构/字数/锚点/禁词检查
  - 闸门 2：`scripts/eval_skill.py` 价值贡献量化测试（delta ≥ +30 达标）
- **结构化决策点** — 单文件 vs router+modules，多书合成做 overlap 分析

## 安装

```bash
git clone https://github.com/fanyty/claude-distill-book.git
cp -r claude-distill-book/distill-book ~/.claude/skills/
```

## 使用

在 Claude Code 中：

```
/distill-book

> 请蒸馏 /path/to/book.pdf 为 skill，名称为 my-domain
```

或直接引用：

```
请用 distill-book 技能把 ~/Downloads/book.pdf 蒸馏成 skill，名称为 my-domain
```

## 目录结构

```
claude-distill-book/
├── distill-book/                  # 元技能本体（安装到 ~/.claude/skills/）
│   ├── SKILL.md                   # 7 步蒸馏流程
│   ├── scripts/
│   │   ├── pdf_to_md.py          # PDF → Markdown 转换
│   │   ├── quality_check.py      # 闸门 1：结构质检
│   │   └── eval_skill.py         # 闸门 2：价值贡献测试
│   └── examples/
│       └── sample-skill.md       # 使用示例
└── examples/
    └── agent-harness-engineering/ # 蒸馏成品示例
        ├── SKILL.md
        └── reference/
```

## 蒸馏流程（7 步）

1. **收集输入** — PDF/Markdown 路径、skill 名称、安装位置
2. **解析源文件** — marker-pdf 或 pdfplumber
3. **原型识别** — 判定书籍类型，选择对应骨架
4. **事实系统化** — 穷尽式提取五类事实（含沉默性事实）
5. **信源分级** — A/B/C/D 四级 + Fidelity Statement
6. **结构化决策** — 单文件 vs router+modules
7. **生成 + 双闸门质检**

详见 [`distill-book/SKILL.md`](distill-book/SKILL.md)。

## 示例：Agent Harness Engineering

`examples/agent-harness-engineering/` 是用本技能蒸馏的成品，源书为
"Agent Harness Engineering: A Survey"（Li et al., 2026）。已通过闸门 1 质检。

## 致谢

本技能整合了社区多个优秀仓库的实践，包括：
- [michaelpersonal/book-distill](https://github.com/michaelpersonal/book-distill)
- [daizhouchen/book-distiller](https://github.com/daizhouchen/book-distiller)
- [bookforge-ai/bookforge-skills](https://github.com/bookforge-ai/bookforge-skills)
- [edgarmrueda-alt/distill-book](https://github.com/edgarmrueda-alt/distill-book)
- [ScavieFae/great-book-skills](https://github.com/ScavieFae/great-book-skills)
- [EdLuxAI/li-lu-worldly-wisdom](https://github.com/EdLuxAI/li-lu-worldly-wisdom)

## License

MIT
