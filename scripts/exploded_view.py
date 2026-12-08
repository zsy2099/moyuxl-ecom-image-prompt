#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工业爆炸图提示词生成器 / Industrial exploded-view prompt builder.

用法 / Usage:
    python3 exploded_view.py --product 笔记本
    python3 exploded_view.py --product laptop --ratio 3:4 --labels --json
    python3 exploded_view.py --list
"""
import argparse
import json
import sys

LAYERS = {
    "笔记本": [
        "top lid (A-cover)", "display assembly: cover glass / LCD panel / backlight / bezel",
        "hinge set", "keyboard assembly: keycaps / scissor mechanism / backlight film",
        "trackpad module", "mid frame", "mainboard: CPU / RAM / cooling fan / heat pipe / I/O ports",
        "battery pack", "speaker pair", "bottom cover", "rubber feet and screws",
    ],
    "手机": [
        "display assembly", "mid frame", "mainboard", "camera modules", "battery",
        "speaker", "haptic motor", "charging-port flex", "back cover", "SIM tray", "screws",
    ],
    "耳机": [
        "silicone ear tip", "front acoustic chamber", "dynamic driver", "rear chamber",
        "battery", "mainboard", "microphone", "charging contacts",
        "charging case: shell / inner liner / battery / PCB / pogo pins",
    ],
    "相机": [
        "front lens group", "aperture unit", "lens barrel", "image sensor assembly",
        "shutter unit", "mainboard", "viewfinder", "battery compartment", "outer shell",
        "lens mount", "screws",
    ],
    "键盘": [
        "keycaps", "switches", "top plate", "PCB", "dampening foam", "bottom case",
        "feet", "cable",
    ],
    "小家电": [
        "outer shell", "decorative trim", "motor", "impeller / working head",
        "control board", "power board", "seals", "base", "fasteners",
    ],
    "通用": [
        "outer shell", "structural bracket", "core functional module", "circuit board",
        "power unit", "connectors", "fasteners",
    ],
}

ALIASES = {
    "笔记本": "笔记本", "laptop": "笔记本", "notebook": "笔记本", "电脑": "笔记本",
    "手机": "手机", "phone": "手机", "smartphone": "手机",
    "耳机": "耳机", "earbuds": "耳机", "headphone": "耳机", "tws": "耳机",
    "相机": "相机", "camera": "相机",
    "键盘": "键盘", "keyboard": "键盘",
    "小家电": "小家电", "appliance": "小家电", "家电": "小家电",
}

RATIOS = {"16:9": (2048, 1152), "3:4": (1536, 2048), "4:3": (2048, 1536), "1:1": (2048, 2048)}

EN = {"笔记本": "laptop", "手机": "smartphone", "耳机": "wireless earbuds",
      "相机": "mirrorless camera", "键盘": "mechanical keyboard",
      "小家电": "small home appliance", "通用": "consumer electronic product"}


def build(product, ratio="16:9", labels=True, line_art=False, brand_neutral=True):
    key = ALIASES.get(product.lower() if product.isascii() else product, "通用")
    layers = LAYERS[key]
    layer_txt = " → ".join(f"{i+1:02d} {l}" for i, l in enumerate(layers))
    text = (
        "thin leader lines with small numeric labels 01-{:02d} placed in the white space at the left, "
        "aligned to one column".format(len(layers))
        if labels else "no text, no labels, no leader lines"
    )
    name_en = EN.get(key, "consumer electronic product")
    n = len(layers)
    prompt = f"""DELIVERABLE: industrial exploded-view technical illustration of a {name_en}, orthographic 45-degree isometric top-down, {ratio}, pure white background #FFFFFF, for product manual and patent figure use.

STYLE: professional industrial CGI, C4D-style hard-surface render, matte materials, realistic PBR, mechanical design standards, no artistic exaggeration, no stylization, no glossy toy look.

ASSEMBLY LOGIC: explode all components along the real assembly axis from outside to inside, in this exact order: {layer_txt}. Every part separated by a uniform, even gap; parts centered on the assembly axis; layered in clean stacked bands; no duplicated parts, no missing parts, no invented components.

COMPOSITION: the {n} layers form a clean STAIRCASE — layer 01 at the upper right, each next layer stepping down and to the left, layer {n:02d} at the lower left; every plate horizontal and parallel, equal horizontal and vertical steps, spanning about 85% of the width and 80% of the height, centered with even white margins; nothing overlaps, no part hidden.

DETAIL: ultra-fine surface detail, accurate material texture (anodized aluminium, matte plastic, PCB green, copper heat pipe, rubber gasket, glass), crisp structural silhouettes, clean edges with no aliasing, visible screw holes, connectors, ribs, chamfers and vents.

LIGHT: soft even three-point studio lighting, neutral 5500-6000K, gentle ambient occlusion only in crevices, no colored gels, no specular hotspots, no shadow spill onto the white background.

TEXT: {text}; small clean sans-serif numerals, perfectly legible, appears once, no other text, no brand name, no logo, no watermark.

CONSTRAINTS: true orthographic projection, no perspective distortion, no motion blur, no grain, no noise, no decorative props, no background gradient, no floor, no reflections, no packaging{', brand marks and silk-screen printing left completely blank' if brand_neutral else ''}. Product identity consistent across all parts."""
    if line_art:
        prompt += "\nVARIANT: patent line-art, black uniform 1.5pt strokes on pure white, no shading, hatching only on section cuts."
    else:
        prompt += "\nVARIANT: clean shaded technical render, matte surfaces, restrained contrast."
    return key, layers, prompt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", default="通用")
    ap.add_argument("--ratio", default="16:9", choices=list(RATIOS))
    ap.add_argument("--no-labels", action="store_true")
    ap.add_argument("--line-art", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        for k, v in LAYERS.items():
            print(f"{k}: {len(v)} layers")
        return

    key, layers, prompt = build(args.product, args.ratio, not args.no_labels, args.line_art)
    w, h = RATIOS[args.ratio]
    if args.json:
        print(json.dumps({"product": key, "layers": layers, "width": w, "height": h,
                          "prompt": prompt}, ensure_ascii=False, indent=2))
    else:
        print(f"# product: {key} | ratio: {args.ratio} ({w}x{h}) | layers: {len(layers)}")
        print(prompt)


if __name__ == "__main__":
    sys.exit(main())
