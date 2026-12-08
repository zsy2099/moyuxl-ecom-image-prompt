#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按产品品类与使用场景推导审美参数，并输出可投喂的提示词骨架。

Derive aesthetic parameters from product category + usage scenario.

用法 / Usage:
    python3 aesthetic_profile.py --category 坚果炒货 --scene 追剧夜
    python3 aesthetic_profile.py --category 茶叶 --scene 早餐办公 --json
    python3 aesthetic_profile.py --list

只读本地矩阵，不联网。Read-only, offline.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MATRIX = Path(__file__).resolve().parent.parent / "references" / "aesthetic-matrix.json"

TREND_LAYER = {
    "layer": "2026 趋势层（可调，不是必须）",
    "dual_layer": "首图走事实层（中性底、颜色与结构准确），2-8 屏走故事层，同一 SKU 统一光逻辑",
    "detox": "道具最多一件且呈使用状态；留白 ≥35%；保留长影",
    "organic": "只用一个原材料语言（木 / 石 / 亚麻 / 牛皮纸），低饱和同色系",
    "honest": "细节真实，不锐化过度、不制造不存在的纹理",
}

HARD_RULES = [
    "材质名词必须点名，不能只写形容词",
    "光源性质 + 方向 + 衰减 + 接触影，四项缺一即为平光",
    "留白 ≥35%，主体非对称，占比 35%-55%",
    "色彩 ≤3 且同色系，强调色只一处",
    "文字块 ≤3，每块逐字引号，出现一次",
    "主张类文字无证据不上图",
]


def load() -> dict:
    with MATRIX.open(encoding="utf-8") as fh:
        return json.load(fh)


def resolve_key(mapping: dict, raw: str) -> str | None:
    if raw in mapping:
        return raw
    for k, v in mapping.items():
        if raw and (raw in k or raw in v.get("label", "")):
            return k
    return None


def build(cat_key: str, scene_key: str, platform: str, size: str) -> dict:
    m = load()
    c = m["categories"][cat_key]
    s = m["scenes"][scene_key]
    prompt = (
        f"DELIVERABLE: {platform} 电商详情页画面，{size}。\n"
        f"SCENE: {s['label']}，{s['buyer_moment']}；环境以{s['palette'][0]}为底，"
        f"道具仅 {('、'.join(s['props'][:c['props_max']]))}。\n"
        f"SUBJECT: {c['label']}；{c['prompt_seed']}。\n"
        f"DETAILS: {', '.join(c['material_cues'][:3])}；接触影清晰，少量真实瑕疵。\n"
        f"LIGHT: {s['light']}；色温 {s['kelvin']}；主光方向明确，向画面边缘渐弱。\n"
        f"LENS: {c['lens']}；{s['composition']}。\n"
        f"TEXT: 逐字写引号，字体与位置按 S5 文案确认；只出现一次，无多余文字。\n"
        f"CONSTRAINTS: 无水印、无 logo、无竞品包装；产品结构不得变形；"
        f"禁 {', '.join(c['risks'][:2])}。"
    )
    return {
        "category": cat_key,
        "scene": scene_key,
        "platform": platform,
        "size": size,
        "aesthetic": {
            "palette": s["palette"],
            "kelvin": s["kelvin"],
            "light": s["light"],
            "lens": c["lens"],
            "composition": s["composition"],
            "mood": s["mood"],
            "avoid": s["avoid"],
            "props_max": c["props_max"],
            "material_cues": c["material_cues"],
            "risks": c["risks"],
        },
        "trend_layer": TREND_LAYER,
        "hard_rules": HARD_RULES,
        "prompt": prompt,
    }


def main() -> int:
    m = load()
    ap = argparse.ArgumentParser(description="审美参数推导 / aesthetic profile")
    ap.add_argument("--category", help="品类，如 坚果炒货 / 茶叶 / 咖啡器具")
    ap.add_argument("--scene", default="早餐办公", help="场景，如 追剧夜 / 送礼 / 厨房烹饪")
    ap.add_argument("--platform", default="天猫", help="平台，用于画幅与规则")
    ap.add_argument("--size", default="3:4, 1330x1773")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true", help="列出可选品类与场景")
    args = ap.parse_args()

    if args.list:
        print("品类:", " / ".join(m["categories"]))
        print("场景:", " / ".join(m["scenes"]))
        return 0

    if not args.category:
        ap.error("需要 --category；用 --list 查看可选项")

    ck = resolve_key(m["categories"], args.category)
    sk = resolve_key(m["scenes"], args.scene)
    if not ck:
        print(f"未收录品类：{args.category}；可选：{' / '.join(m['categories'])}", file=sys.stderr)
        return 2
    if not sk:
        print(f"未收录场景：{args.scene}；可选：{' / '.join(m['scenes'])}", file=sys.stderr)
        return 2

    p = build(ck, sk, args.platform, args.size)
    if args.json:
        print(json.dumps(p, ensure_ascii=False, indent=2))
        return 0

    a = p["aesthetic"]
    print(f"品类 {ck} × 场景 {sk}（{args.platform}）")
    print("-" * 60)
    print(f"底色      {a['palette']}")
    print(f"色温      {a['kelvin']}")
    print(f"光        {a['light']}")
    print(f"镜头      {a['lens']}")
    print(f"构图      {a['composition']}")
    print(f"情绪      {a['mood']}")
    print(f"道具上限  {a['props_max']}")
    print(f"材质词    {', '.join(a['material_cues'])}")
    print(f"避坑      {', '.join(a['avoid'] + a['risks'])}")
    print("-" * 60)
    print(p["prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
