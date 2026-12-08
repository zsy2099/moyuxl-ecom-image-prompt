#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""电商详情图套件资源解析器 / E-commerce detail-image suite resolver.

按 references/suite-source-map.md 的路由表，在本地定位六个上游仓库的真实文件。
Resolves real asset paths for the six upstream repos per the routing table.

用法 / Usage:
    python3 suite_resolve.py                    # 全部源与阶段
    python3 suite_resolve.py --stage prompt     # 单阶段取用顺序
    python3 suite_resolve.py --json             # 机器可读
    python3 suite_resolve.py --check            # 仓库新鲜度

只读，不联网，不调用任何外部 API。Read-only, offline, no external API.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
from pathlib import Path

if hasattr(signal, "SIGPIPE"):  # 管道被提前关闭时安静退出 / quiet exit on early pipe close
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)

REPO_ROOT = Path(os.environ.get("SUITE_REPO_ROOT", "/home/user/repos"))
SKILL_ROOT = Path(
    os.environ.get("SUITE_SKILL_ROOT", "/home/user/.doubao/agent_mode/workspace/.user_skills")
)

# id, 名称, 仓库名, 本地技能名(可选), 许可, 角色, 资产 glob, 服务阶段
SOURCES = [
    {
        "id": "S1",
        "name": "场景模板与套图 Lock",
        "repo": "gpt-image2-ecommerce",
        "skill": None,
        "license": "MIT",
        "role": "39 个场景模板 / Campaign Style Lock / 平台预检",
        "assets": [
            ("scenarios", "references/scenarios/*.json"),
            ("style_lock", "references/campaign-style-lock.md"),
            ("platform", "references/platform-constraints.md"),
            ("blacklist", "references/style-blacklist.md"),
            ("compliance_script", "scripts/compliance_check.py"),
        ],
        "stages": ["prompt", "compliance"],
    },
    {
        "id": "S2",
        "name": "详情页编排与多屏叙事",
        "repo": "MxPage",
        "skill": None,
        "license": "MIT",
        "role": "屏序结构 / 详情页提示词 / 商业参考样本",
        "assets": [
            ("prompts", "lib/ai/prompts/*.ts"),
            ("detail_prompts", "lib/detail-runs/image-prompts-v4.ts"),
            ("copy_studies", "lib/ai/prompts/commerce-copy-studies.json"),
            ("research_cases", "lib/ai/prompts/commerce-research-cases.json"),
            ("doc", "docs/detail-page-prompt-research.md"),
        ],
        "stages": ["research", "storyboard", "copy"],
    },
    {
        "id": "S3",
        "name": "中文流水线与字段模板",
        "repo": "OneMix",
        "skill": None,
        "license": "GPL-3.0",
        "role": "OCR→关键字段→主图→详情图 提示词",
        "assets": [
            ("templates", "backend/onemix/services/prompt_templates.py"),
        ],
        "stages": ["research", "prompt"],
    },
    {
        "id": "S4",
        "name": "内置生图执行层",
        "repo": "ecom-details-image",
        "skill": "ecom-details-image",
        "license": "见仓库",
        "role": "已适配 image_gen / image_edit 的执行规则",
        "assets": [
            ("templates", "references/templates/*"),
            ("prompt_cases", "prompts/*/*.txt"),
            ("case_images", "docs/case/*.jpg"),
            ("skill_md", "SKILL.md"),
            ("field_notes", "references/field-notes-2026-11.md", True, True),
        ],
        "stages": ["render", "prompt"],
    },
    {
        "id": "S5",
        "name": "合规与五维自审",
        "repo": "ecommerce-visual-copywriting-skill",
        "skill": "ecommerce-visual-copywriting",
        "license": "MIT",
        "role": "证据边界 / 合规规则 / 平台 playbook / 自审",
        "assets": [
            ("compliance", "references/compliance-rules.md"),
            ("copy_rules", "references/copy-quality-rules.md"),
            ("platforms", "references/platform-playbooks.md"),
            ("contracts", "references/output-contracts.md"),
            ("sources", "references/source-notes.md"),
            ("categories", "references/category-notes.md"),
        ],
        "stages": ["compliance", "copy", "qa"],
    },
    {
        "id": "S6",
        "name": "批处理与精确复刻",
        "repo": "codexQIYU-image-workflow",
        "skill": None,
        "license": "见仓库",
        "role": "10 个子技能 / prompt optimizer / 质检清单",
        "assets": [
            ("skills", "ecommerce-image-workflow 2/skills/*/SKILL.md"),
            ("guidelines", "ecommerce-image-workflow 2/references/prompt-guidelines.md"),
            ("checklist", "ecommerce-image-workflow 2/references/quality-checklist.md"),
            ("optimizer", "ecommerce-image-workflow 2/references/gpt-image-2-prompt-optimizer.md"),
        ],
        "stages": ["prompt", "batch", "qa"],
    },
]

STAGE_ORDER = {
    "research": ["S3", "S2"],
    "copy": ["S5", "S2"],
    "storyboard": ["S2", "S6"],
    "prompt": ["S1", "S3", "S6", "S4"],
    "render": ["S4"],
    "compliance": ["S5", "S1"],
    "qa": ["S5", "S6"],
    "batch": ["S6", "S1"],
}

STAGE_LABEL = {
    "research": "调研卖点",
    "copy": "图内文案",
    "storyboard": "16 屏分镜",
    "prompt": "逐屏提示词",
    "render": "生图",
    "compliance": "合规审查",
    "qa": "质检自审",
    "batch": "批量与换品",
}


def base_dir(src: dict) -> Path | None:
    """仓库目录优先，其次本地技能目录。Repo dir first, then installed skill dir."""
    d = REPO_ROOT / src["repo"]
    if d.is_dir():
        return d
    if src.get("skill"):
        d = SKILL_ROOT / src["skill"]
        if d.is_dir():
            return d
    return None


def resolve(src: dict) -> dict:
    base = base_dir(src)
    out = {
        "id": src["id"],
        "name": src["name"],
        "repo": src["repo"],
        "license": src["license"],
        "role": src["role"],
        "stages": src["stages"],
        "installed": base is not None,
        "base": str(base) if base else None,
        "assets": [],
    }
    if not base:
        return out
    for asset in src["assets"]:
        label, pattern = asset[0], asset[1]
        optional = asset[2] if len(asset) > 2 else False
        skill_fallback = asset[3] if len(asset) > 3 else False
        hits = sorted(str(p) for p in base.glob(pattern))
        if not hits and skill_fallback and src.get("skill"):
            alt = SKILL_ROOT / src["skill"]
            if alt.is_dir() and alt != base:
                hits = sorted(str(p) for p in alt.glob(pattern))
        out["assets"].append(
            {
                "label": label,
                "pattern": pattern,
                "optional": optional,
                "count": len(hits),
                "paths": hits[:3],
            }
        )
    return out


def git_date(repo: Path) -> str | None:
    try:
        return subprocess.run(
            ["git", "-C", str(repo), "log", "-1", "--format=%cs"],
            capture_output=True, text=True, timeout=10,
        ).stdout.strip() or None
    except Exception:
        return None


def print_human(rows: list[dict]) -> None:
    print("电商详情图套件 / Detail-image suite")
    print(f"仓库根 / repo root: {REPO_ROOT}")
    print("-" * 78)
    for r in rows:
        flag = "OK " if r["installed"] else "缺失"
        print(f"[{r['id']}] {flag} {r['repo']:<34} {r['license']}")
        print(f"      角色: {r['role']}")
        for a in r["assets"]:
            mark = "✓" if a["count"] else "✗"
            print(f"      {mark} {a['label']:<16} {a['count']:>3} 项  {a['pattern']}")
            for p in a["paths"][:1]:
                print(f"          → {p}")
    print("-" * 78)
    print("阶段取用顺序 / stage order:")
    for stage, ids in STAGE_ORDER.items():
        print(f"  {stage:<11} {STAGE_LABEL[stage]:<10} {' → '.join(ids)}")


def main() -> int:
    ap = argparse.ArgumentParser(description="电商详情图套件资源解析 / suite resolver")
    ap.add_argument("--stage", choices=sorted(STAGE_ORDER), help="只看某阶段的取用顺序")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--check", action="store_true", help="仓库新鲜度与缺失资产")
    args = ap.parse_args()

    rows = [resolve(s) for s in SOURCES]
    index = {r["id"]: r for r in rows}

    if args.check:
        problems = []
        for r in rows:
            if not r["installed"]:
                problems.append(f"{r['id']} {r['repo']} 未安装")
                continue
            for a in r["assets"]:
                if a["count"] == 0 and not a.get("optional"):
                    problems.append(f"{r['id']} {r['repo']} 缺少 {a['pattern']}")
        dates = {r["id"]: git_date(Path(r["base"])) for r in rows if r["base"]}
        report = {"ok": not problems, "problems": problems, "last_commit": dates}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if not problems else 1

    if args.stage:
        ids = STAGE_ORDER[args.stage]
        payload = {
            "stage": args.stage,
            "label": STAGE_LABEL[args.stage],
            "order": [
                {"id": i, "repo": index[i]["repo"], "base": index[i]["base"],
                 "role": index[i]["role"], "assets": index[i]["assets"]}
                for i in ids
            ],
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"{args.stage} / {STAGE_LABEL[args.stage]}")
            for i in ids:
                r = index[i]
                print(f"  {i} {r['repo']}  {'OK' if r['installed'] else '缺失'}")
                for a in r["assets"][:2]:
                    for p in a["paths"][:1]:
                        print(f"      {p}")
        return 0

    if args.json:
        print(json.dumps({"sources": rows, "stage_order": STAGE_ORDER}, ensure_ascii=False, indent=2))
    else:
        print_human(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
