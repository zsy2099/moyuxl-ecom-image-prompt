#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反推提示词编译器 / Reverse-prompt compiler.

把人工/视觉模型产出的 12 项观察 JSON 编译成标准四段交付物。
Compiles a 12-point observation JSON into the standard 4-section deliverable.

用法 / Usage:
    python3 reverse_prompt.py --json obs.json
    cat obs.json | python3 reverse_prompt.py
"""
import argparse
import json
import sys

FIELDS = [
    ("count", "1 数量"), ("subject", "2 主体"), ("action", "3 动作与交互"),
    ("composition", "4 构图"), ("shot", "5 景别与机位"), ("lens", "6 镜头"),
    ("light", "7 光线"), ("color", "8 色彩"), ("space", "9 空间层级"),
    ("material", "10 材质与表面"), ("style", "11 风格与参考"), ("text", "12 文字与版式"),
]


def val(d, k):
    v = d.get(k)
    if v is None or (isinstance(v, str) and not v.strip()):
        return "不可辨"
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default="-")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    raw = sys.stdin.read() if args.json == "-" else open(args.json, encoding="utf-8").read()
    d = json.loads(raw)

    missing = [label for k, label in FIELDS if not d.get(k)]
    negatives = d.get("negative", [])
    problems = []
    if missing:
        problems.append("缺少观察项: " + "、".join(missing))
    if not d.get("prompt_a"):
        problems.append("缺少格式 A")
    if not d.get("prompt_b"):
        problems.append("缺少格式 B")
    if isinstance(negatives, list) and not (8 <= len(negatives) <= 12):
        problems.append(f"负面词数量 {len(negatives)}，建议 8-12 个")

    if args.check:
        print(json.dumps({"ok": not problems, "problems": problems}, ensure_ascii=False, indent=2))
        return 0 if not problems else 1

    out = ["# 第一步 观察清单", ""]
    for k, label in FIELDS:
        out.append(f"**{label}**：{val(d, k)}")
        out.append("")

    out += ["# 第二步 提示词", "", "## 格式 A｜自然语言版（豆包 / 即梦 Seedream）", "",
            val(d, "prompt_a"), "", "## 格式 B｜关键词版（SD / Midjourney）", "",
            "**正向**：" + val(d, "prompt_b"), "",
            "**负面**：" + ", ".join(negatives) if negatives else "**负面**：不可辨", ""]

    out += ["# 第三步 参数", "",
            f"画幅比例：{val(d, 'ratio')} ｜ 建议模型：{val(d, 'model')} ｜ "
            f"风格强度：{val(d, 'strength')} ｜ 随机种子：{val(d, 'seed')}", ""]

    out += ["# 第四步 置信度", ""]
    for key, label in [("certain", "确定"), ("inferred", "推测"), ("unclear", "不可辨")]:
        items = d.get(key) or []
        out.append(f"- **{label}**：{'；'.join(items) if items else '无'}")
    out += ["", f"**最易崩**：{val(d, 'risk')}", "", f"**只改这一项**：{val(d, 'fix')}", ""]

    if problems:
        out += ["> 待补： " + "；".join(problems)]
    print("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
