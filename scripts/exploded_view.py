#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工业爆炸图提示词生成器 / Industrial exploded-view prompt builder.

用法 / Usage:
    python3 exploded_view.py --product 笔记本
    python3 exploded_view.py --product laptop --style graphite --json
    python3 exploded_view.py --list
    python3 exploded_view.py --list-styles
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
    "家具": [
        "top surface", "edge banding", "frame", "cross rails", "legs", "brackets",
        "hardware and screws",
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
    "家具": "家具", "furniture": "家具", "椅子": "家具", "桌": "家具",
}

RATIOS = {"16:9": (2048, 1152), "3:4": (1536, 2048), "4:3": (2048, 1536), "1:1": (2048, 2048)}

EN = {"笔记本": "laptop", "手机": "smartphone", "耳机": "wireless earbuds",
      "相机": "mirrorless camera", "键盘": "mechanical keyboard",
      "小家电": "small home appliance", "家具": "furniture piece",
      "通用": "consumer electronic product"}

STYLES = {
    "white": {
        "name": "纯白技术版",
        "background": "pure white background #FFFFFF, no gradient, no floor",
        "light": "soft even three-point studio lighting, neutral 5500-6000K, almost shadowless, no colored gels, no specular hotspots",
        "palette": "neutral material colors only, no background color",
        "extra": "no shadow spill onto the background, print-ready",
    },
    "graphite": {
        "name": "深石墨高级版",
        "background": "deep graphite background with a subtle vertical gradient from #1B1B1D at the top to #2B2B2E at the bottom, no floor line",
        "light": "cool key light 5600K from upper left, one narrow rim light along the right edges, deep but detailed shadows, large soft bounce from below",
        "palette": "graphite black, anodized silver, copper accent only on heat pipes, one small red accent",
        "extra": "premium launch-keynote mood, controlled specular streaks, no lens flare, no glow",
    },
    "warm_studio": {
        "name": "暖灰影棚版",
        "background": "warm grey seamless studio backdrop, subtle gradient from #E9E3D8 to #DCD3C4, no props",
        "light": "warm 4000K key light from upper left, large reflector fill from the right, long soft contact shadows, gentle material warmth",
        "palette": "warm grey, leather brown, brass, ivory, muted olive",
        "extra": "tactile material-first mood, visible grain and texture, no gloss",
    },
    "colorfield": {
        "name": "色域编辑版",
        "background": "flat single-color field of muted deep olive #3A4034, evenly lit, no gradient banding, no props",
        "light": "single 45-degree key light from upper left, crisp clean edge highlights, controlled soft shadow on the background",
        "palette": "muted olive field, product keeps its own material colors, one warm metallic accent",
        "extra": "editorial poster composition, generous negative space, strong silhouette separation",
    },
    "blueprint": {
        "name": "蓝图线稿版",
        "background": "deep engineering blue #0E2A47 flat background, no gradient",
        "light": "no photographic lighting, uniform line rendering, thin white lines, hatching only on section cuts",
        "palette": "white and pale cyan lines on deep blue",
        "extra": "patent drawing style, uniform 1.5pt stroke weight, no shading, no materials",
    },
    "material_scene": {
        "name": "材质对位版",
        "background": "the background surface is the product's own material family — brushed steel, concrete, walnut wood or linen — no other props",
        "light": "low grazing light 4300K from the left to reveal surface texture, soft shadow falling away from camera",
        "palette": "material-native tones, low saturation, one metallic accent",
        "extra": "real tactile surface, micro-texture visible, no decorative styling",
    },
}

AUTO_STYLE = {
    "笔记本": "graphite", "手机": "graphite", "耳机": "warm_studio",
    "相机": "warm_studio", "键盘": "material_scene", "小家电": "white",
    "家具": "material_scene", "通用": "graphite",
}


def build(product, ratio="16:9", labels=True, line_art=False, brand_neutral=True, style=None):
    key = ALIASES.get(product.lower() if product.isascii() else product, "通用")
    layers = LAYERS[key]
    n = len(layers)
    layer_txt = " → ".join(f"{i+1:02d} {l}" for i, l in enumerate(layers))
    style_key = style if style in STYLES else AUTO_STYLE.get(key, "graphite")
    if line_art:
        style_key = "blueprint"
    st = STYLES[style_key]
    text = (
        f"thin leader lines with small numeric labels 01-{n:02d} placed in the empty margin at the left, "
        "aligned to one column and to its own layer; small clean sans-serif numerals, perfectly legible, "
        "each number appears once, no other text, no brand name, no logo, no watermark"
        if labels else "no text, no labels, no leader lines"
    )
    prompt = f"""DELIVERABLE: industrial exploded-view technical illustration of a {EN.get(key, 'consumer electronic product')}, orthographic 45-degree isometric top-down, {ratio}, for product manual, structural presentation and patent figure use.

STYLE: professional industrial CGI, C4D-style hard-surface render, matte materials, realistic PBR, mechanical design standards, no artistic exaggeration, no stylization, no glossy toy look.

ASSEMBLY LOGIC: explode all components along the real assembly axis from outside to inside, in this exact order: {layer_txt}. Every part separated by one uniform gap; parts centered on the assembly axis; no duplicated parts, no missing parts, no invented components.

COMPOSITION: the {n} layers form a clean STAIRCASE — layer 01 at the upper right, each next layer stepping down and to the left, layer {n:02d} at the lower left; every plate horizontal and parallel, equal horizontal and vertical steps, spanning about 85% of the width and 80% of the height, centered with even margins; nothing overlaps, no part hidden.

MATERIAL & LIGHT: {st['light']}; {st['palette']}; accurate material response — anodized aluminium with a narrow continuous specular streak, matte magnesium with broad low sheen, glass with one dark reflection band, copper heat pipe warm and small, PCB matte green with visible silkscreen, rubber with no specular, leather with grain under grazing light.

BACKGROUND: {st['background']}; {st['extra']}.

DETAIL: ultra-fine surface detail, crisp structural silhouettes, clean edges with no aliasing, visible screw bosses, ribbon connectors, ribs, chamfers and vents, keys clearly individual.

TEXT: {text}.

CONSTRAINTS: true orthographic projection, no perspective distortion, no motion blur, no grain, no noise, no decorative props, no lens flare, no glow, no floating particles, no packaging{' , brand marks and silk-screen printing left completely blank' if brand_neutral else ''}. All {n} parts shown, consistent product identity.
VARIANT: {'patent line-art, black uniform 1.5pt strokes on white, no shading, hatching only on section cuts' if line_art else 'clean shaded technical render with controlled specular, restrained contrast'}."""
    return key, layers, style_key, st["name"], prompt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", default="通用")
    ap.add_argument("--ratio", default="16:9", choices=list(RATIOS))
    ap.add_argument("--style", default=None, choices=list(STYLES))
    ap.add_argument("--no-labels", action="store_true")
    ap.add_argument("--line-art", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--list-styles", action="store_true")
    args = ap.parse_args()

    if args.list:
        for k, v in LAYERS.items():
            print(f"{k}: {len(v)} layers, default style {AUTO_STYLE.get(k)}")
        return
    if args.list_styles:
        for k, v in STYLES.items():
            print(f"{k}: {v['name']}")
        return

    key, layers, style_key, style_name, prompt = build(
        args.product, args.ratio, not args.no_labels, args.line_art, True, args.style)
    w, h = RATIOS[args.ratio]
    if args.json:
        print(json.dumps({"product": key, "layers": layers, "style": style_key,
                          "style_name": style_name, "width": w, "height": h,
                          "prompt": prompt}, ensure_ascii=False, indent=2))
    else:
        print(f"# product: {key} | style: {style_key} ({style_name}) | ratio: {args.ratio} ({w}x{h}) | layers: {len(layers)}")
        print(prompt)


if __name__ == "__main__":
    sys.exit(main())
