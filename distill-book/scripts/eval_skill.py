#!/usr/bin/env python3
"""
双闸门质检 - 闸门 2：价值贡献量化测试
对比"加载 Skill" vs "不加载 Skill"的回答质量，delta >= 30 才算合格。

由于无法直接调用 LLM，本脚本提供框架：
1. 接收测试 prompt 列表（JSON）
2. 输出对比模板，供人工或外部 LLM 评估
3. 解析评估结果，计算 delta
4. 给出最终结论

使用方式：
  # 1. 生成测试模板
  python3 eval_skill.py <skill-dir> --generate-templates

  # 2. 执行测试（需人工或脚本调用 LLM）
  #    对每个 prompt，分别用"裸模型"和"加载 skill"回答，记录到 results.json

  # 3. 评估结果
  python3 eval_skill.py <skill-dir> --eval results.json
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


# 价值贡献达标线
DELTA_THRESHOLD = 30

# 默认测试 prompt 模板（根据 skill 调整）
DEFAULT_PROMPT_TEMPLATES = [
    {
        "id": "concept_recall",
        "prompt": "请列举 {domain} 中 3 个最重要的核心概念，并解释其关系",
        "depth": "shallow",
        "weight": 1.0,
    },
    {
        "id": "workflow_application",
        "prompt": "给定场景：{scenario}，请按 {domain} 的方法论给出具体步骤",
        "depth": "medium",
        "weight": 1.5,
    },
    {
        "id": "tradeoff_analysis",
        "prompt": "在 {domain} 中，{concept_a} 和 {concept_b} 的权衡是什么？何时选哪个？",
        "depth": "deep",
        "weight": 2.0,
    },
    {
        "id": "failure_mode",
        "prompt": "{domain} 实践中最常见的 3 个错误是什么？如何规避？",
        "depth": "deep",
        "weight": 2.0,
    },
    {
        "id": "edge_case",
        "prompt": "当 {domain} 的标准方法在 {edge_condition} 下失效时，应如何处理？",
        "depth": "expert",
        "weight": 2.5,
    },
]

# 评估维度（每个维度 0-100 分）
EVAL_DIMENSIONS = [
    "accuracy",        # 准确性：是否正确
    "specificity",     # 具体性：是否引用书中的具体概念/数字/方法
    "completeness",    # 完整性：是否覆盖关键点
    "actionability",   # 可操作性：是否可执行
    "depth",           # 深度：是否触及深层原理
]


def generate_templates(skill_dir: Path) -> dict:
    """生成测试模板"""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"[ERROR] SKILL.md 不存在: {skill_md}")
        sys.exit(1)

    content = skill_md.read_text(encoding="utf-8")

    # 从 description 提取 domain
    import re
    desc_match = re.search(r"description:\s*>?\s*(.*?)(?=\n[a-z]|\n---)", content, re.DOTALL)
    domain = "该领域"
    if desc_match:
        desc = desc_match.group(1).strip().replace("\n", " ")
        # 简单提取第一个名词短语
        if "：" in desc:
            domain = desc.split("：")[0].strip()
        elif "," in desc:
            domain = desc.split(",")[0].strip()
        else:
            domain = desc[:20]

    templates = []
    for t in DEFAULT_PROMPT_TEMPLATES:
        prompt = t["prompt"].format(
            domain=domain,
            scenario="<具体场景>",
            concept_a="<概念A>",
            concept_b="<概念B>",
            edge_condition="<边缘条件>",
        )
        templates.append({
            "id": t["id"],
            "prompt": prompt,
            "depth": t["depth"],
            "weight": t["weight"],
            "baseline_response": "",   # 裸模型回答
            "skill_response": "",      # 加载 skill 后回答
            "scores": {
                "baseline": {d: 0 for d in EVAL_DIMENSIONS},
                "skill": {d: 0 for d in EVAL_DIMENSIONS},
            },
        })

    return {
        "skill_dir": str(skill_dir),
        "domain": domain,
        "generated_at": datetime.now().isoformat(),
        "prompts": templates,
    }


def evaluate_results(results_path: Path) -> dict:
    """评估结果，计算 delta"""
    with open(results_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    total_weighted_baseline = 0
    total_weighted_skill = 0
    total_weight = 0
    prompt_results = []

    for p in results["prompts"]:
        weight = p["weight"]
        baseline_scores = p["scores"]["baseline"]
        skill_scores = p["scores"]["skill"]

        # 加权平均
        baseline_avg = sum(baseline_scores.values()) / len(baseline_scores)
        skill_avg = sum(skill_scores.values()) / len(skill_scores)

        delta = skill_avg - baseline_avg
        weighted_delta = delta * weight

        total_weighted_baseline += baseline_avg * weight
        total_weighted_skill += skill_avg * weight
        total_weight += weight

        prompt_results.append({
            "id": p["id"],
            "depth": p["depth"],
            "baseline_avg": round(baseline_avg, 1),
            "skill_avg": round(skill_avg, 1),
            "delta": round(delta, 1),
            "weighted_delta": round(weighted_delta, 1),
            "passed": delta >= DELTA_THRESHOLD,
        })

    overall_baseline = total_weighted_baseline / total_weight if total_weight else 0
    overall_skill = total_weighted_skill / total_weight if total_weight else 0
    overall_delta = overall_skill - overall_baseline

    return {
        "overall": {
            "baseline_score": round(overall_baseline, 1),
            "skill_score": round(overall_skill, 1),
            "delta": round(overall_delta, 1),
            "threshold": DELTA_THRESHOLD,
            "passed": overall_delta >= DELTA_THRESHOLD,
        },
        "prompts": prompt_results,
    }


def main():
    parser = argparse.ArgumentParser(description="价值贡献量化测试")
    parser.add_argument("skill_dir", help="Skill 目录路径")
    parser.add_argument("--generate-templates", action="store_true",
                        help="生成测试模板（第一步）")
    parser.add_argument("--eval", metavar="RESULTS_JSON",
                        help="评估结果（第三步）")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).resolve()

    if args.generate_templates:
        print(f"=" * 60)
        print(f"生成测试模板")
        print(f"=" * 60)
        templates = generate_templates(skill_dir)
        output_path = skill_dir / "eval_templates.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(templates, f, ensure_ascii=False, indent=2)
        print(f"\n✅ 模板已生成: {output_path}")
        print(f"\n下一步:")
        print(f"  1. 编辑该文件，填入 baseline_response 和 skill_response")
        print(f"  2. 对每个回答按 5 个维度打分（0-100）：{EVAL_DIMENSIONS}")
        print(f"  3. 运行: python3 eval_skill.py {skill_dir} --eval {output_path}")
        return

    if args.eval:
        results_path = Path(args.eval)
        if not results_path.exists():
            print(f"[ERROR] 结果文件不存在: {results_path}")
            sys.exit(1)

        print(f"=" * 60)
        print(f"价值贡献量化测试 - 评估结果")
        print(f"=" * 60)

        evaluation = evaluate_results(results_path)

        print(f"\n📊 各 prompt 结果:")
        print(f"{'ID':<25} {'深度':<10} {'基线':<8} {'Skill':<8} {'Delta':<8} {'结果':<6}")
        print("-" * 70)
        for p in evaluation["prompts"]:
            status = "✅" if p["passed"] else "❌"
            print(f"{p['id']:<25} {p['depth']:<10} {p['baseline_avg']:<8.1f} "
                  f"{p['skill_avg']:<8.1f} {p['delta']:<8.1f} {status}")

        print("-" * 70)
        o = evaluation["overall"]
        print(f"\n📈 总体结果:")
        print(f"  基线分数:  {o['baseline_score']}")
        print(f"  Skill 分数: {o['skill_score']}")
        print(f"  Delta:     {o['delta']}")
        print(f"  达标线:    {o['threshold']}")
        print(f"  结果:      {'✅ 通过' if o['passed'] else '❌ 未达标，需回炉'}")

        print(f"\n{'=' * 60}")
        if o["passed"]:
            print(f"闸门 2 结果: ✅ 通过（delta {o['delta']} >= {o['threshold']}）")
            sys.exit(0)
        else:
            print(f"闸门 2 结果: ❌ 失败（delta {o['delta']} < {o['threshold']}）")
            sys.exit(2)

    parser.print_help()


if __name__ == "__main__":
    main()
