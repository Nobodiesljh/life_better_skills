#!/usr/bin/env python3
"""Render recipe ingredient cards and cooking flow diagrams as warm SVG images."""
from __future__ import annotations

import argparse
import html
import json
import os
import re
from typing import Dict, List

CATEGORY_COLORS = {
    "主料": ("#FFF3E6", "#E87524"),
    "辅料": ("#EEF8EC", "#3D8B4E"),
    "调味料": ("#FFF8D8", "#B97800"),
    "其他": ("#F4F4F4", "#6B7280"),
}
ORDER = ["主料", "辅料", "调味料", "其他"]


def safe_base(text: str, fallback: str) -> str:
    text = re.sub(r"[^\w\u4e00-\u9fa5-]+", "_", str(text or "")).strip("_")
    return text[:40] or fallback


def safe_filename(text: str, fallback: str) -> str:
    return safe_base(text, fallback) + ".svg"


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def wrap_text(text: str, max_chars: int = 18) -> List[str]:
    text = str(text or "")
    if len(text) <= max_chars:
        return [text]
    return [text[i:i + max_chars] for i in range(0, len(text), max_chars)]


def render_recipe(recipe: Dict) -> str:
    grouped = {cat: [] for cat in ORDER}
    for ing in recipe.get("ingredients", []):
        grouped.setdefault(ing.get("category", "其他"), []).append(ing)

    row_h = 34
    section_gap = 18
    y = 150
    blocks = []
    for cat in ORDER:
        items = grouped.get(cat, [])
        if not items:
            continue
        bg, fg = CATEGORY_COLORS.get(cat, CATEGORY_COLORS["其他"])
        blocks.append(f'<rect x="42" y="{y}" width="516" height="30" rx="15" fill="{bg}"/>')
        blocks.append(f'<text x="62" y="{y+21}" font-size="16" font-weight="700" fill="{fg}">{esc(cat)}</text>')
        y += 44
        for ing in items:
            name = esc(ing.get("name", ""))
            amount = esc(ing.get("amount", "未标注"))
            conf = ing.get("confidence", "")
            dot_color = fg
            blocks.append(f'<circle cx="58" cy="{y-7}" r="4" fill="{dot_color}"/>')
            blocks.append(f'<text x="72" y="{y}" font-size="15" fill="#263238" font-weight="600">{name}</text>')
            blocks.append(f'<text x="520" y="{y}" font-size="15" fill="#4B5563" text-anchor="end">{amount}</text>')
            if conf == "low":
                blocks.append(f'<text x="72" y="{y+18}" font-size="11" fill="#9CA3AF">需复核</text>')
                y += 14
            y += row_h
        y += section_gap

    if not recipe.get("ingredients"):
        blocks.append(f'<text x="300" y="210" font-size="18" fill="#9CA3AF" text-anchor="middle">未识别到明确食材</text>')
        y = 260

    height = max(420, y + 42)
    title_lines = wrap_text(recipe.get("title") or "美食原材料清单", 18)
    title_svg = []
    ty = 72
    for line in title_lines[:2]:
        title_svg.append(f'<text x="42" y="{ty}" font-size="26" font-weight="800" fill="#2F2A24">{esc(line)}</text>')
        ty += 34
    platform = esc(recipe.get("platform", "social"))
    url = esc(recipe.get("url", ""))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{height}" viewBox="0 0 600 {height}">
  <rect width="600" height="{height}" fill="#FFF7ED"/>
  <rect x="24" y="24" width="552" height="{height-48}" rx="28" fill="#FFFFFF" stroke="#F2D7B6" stroke-width="2"/>
  <circle cx="530" cy="72" r="28" fill="#F97316" opacity="0.16"/>
  <circle cx="498" cy="104" r="18" fill="#16A34A" opacity="0.14"/>
  {''.join(title_svg)}
  <text x="42" y="126" font-size="13" fill="#8A6F58">来源：{platform}</text>
  <line x1="42" y1="138" x2="558" y2="138" stroke="#F3E2CF" stroke-width="2"/>
  {''.join(blocks)}
  <text x="42" y="{height-42}" font-size="11" fill="#B7A08B">{url[:78]}</text>
</svg>'''


def infer_steps(recipe: Dict) -> List[Dict]:
    if recipe.get("steps"):
        return recipe["steps"]
    steps = []
    text_sources = []
    for key in ("text", "asr_text", "ocr_text"):
        if recipe.get(key):
            text_sources.append(str(recipe[key]))
    text = "\n".join(text_sources)
    pattern = r"(\d{2}:\d{2})\s*([^：:\n]{2,18})[：:]\s*([^\n。]+(?:。|$))"
    for idx, m in enumerate(re.finditer(pattern, text), 1):
        desc = m.group(3).strip("。 ")
        materials = [ing["name"] for ing in recipe.get("ingredients", []) if ing.get("name") and ing["name"] in desc]
        steps.append({"name": m.group(2).strip(), "description": desc, "materials": materials, "time": m.group(1)})
    return steps


def render_flow(recipe: Dict) -> str:
    steps = infer_steps(recipe)
    if not steps:
        steps = [{"name": "烹饪流程", "description": "未提取到明确步骤", "materials": [], "time": ""}]
    width = 920
    margin = 40
    node_w = 780
    node_h = 118
    gap = 34
    start_y = 150
    height = max(420, start_y + len(steps) * (node_h + gap) + 60)
    title = esc((recipe.get("title") or "菜谱") + " · 烹饪流程")
    platform = esc(recipe.get("platform", "social"))
    url = esc(recipe.get("url", ""))
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto" markerUnits="strokeWidth">
      <path d="M2,2 L10,6 L2,10 Z" fill="#E87524"/>
    </marker>
  </defs>
  <rect width="{width}" height="{height}" fill="#FFF7ED"/>
  <rect x="24" y="24" width="{width-48}" height="{height-48}" rx="30" fill="#FFFFFF" stroke="#F2D7B6" stroke-width="2"/>
  <circle cx="{width-100}" cy="76" r="32" fill="#F97316" opacity="0.16"/>
  <circle cx="{width-145}" cy="112" r="20" fill="#16A34A" opacity="0.14"/>
  <text x="48" y="78" font-size="28" font-weight="800" fill="#2F2A24">{title}</text>
  <text x="48" y="112" font-size="13" fill="#8A6F58">来源：{platform}</text>
  <line x1="48" y1="132" x2="{width-48}" y2="132" stroke="#F3E2CF" stroke-width="2"/>
''']
    for idx, step in enumerate(steps, 1):
        y = start_y + (idx - 1) * (node_h + gap)
        cx = margin + 25
        parts.append(f'  <circle cx="{cx}" cy="{y+34}" r="20" fill="#E87524"/>')
        parts.append(f'  <text x="{cx}" y="{y+41}" font-size="16" font-weight="800" fill="#FFFFFF" text-anchor="middle">{idx}</text>')
        parts.append(f'  <rect x="{margin+55}" y="{y}" width="{node_w}" height="{node_h}" rx="20" fill="#FFFDF9" stroke="#F2D7B6" stroke-width="2"/>')
        step_name = esc(step.get("name") or f"步骤 {idx}")
        time = esc(step.get("time", ""))
        parts.append(f'  <text x="{margin+82}" y="{y+32}" font-size="18" font-weight="800" fill="#2F2A24">{step_name}</text>')
        if time:
            parts.append(f'  <text x="{margin+node_w+20}" y="{y+32}" font-size="13" fill="#B97800" text-anchor="end">{time}</text>')
        desc_lines = wrap_text(step.get("description", ""), 42)[:2]
        dy = y + 58
        for line in desc_lines:
            parts.append(f'  <text x="{margin+82}" y="{dy}" font-size="13" fill="#6B5B4B">{esc(line)}</text>')
            dy += 18
        materials = step.get("materials") or []
        mat_text = "、".join(materials[:10]) if materials else "未标注"
        parts.append(f'  <rect x="{margin+82}" y="{y+88}" width="{node_w-54}" height="22" rx="11" fill="#EEF8EC"/>')
        parts.append(f'  <text x="{margin+96}" y="{y+104}" font-size="12" fill="#3D8B4E">材料：{esc(mat_text)}</text>')
        if idx < len(steps):
            x = margin + 25
            y1 = y + node_h + 4
            y2 = y + node_h + gap - 10
            parts.append(f'  <path d="M{x},{y1} L{x},{y2}" stroke="#E87524" stroke-width="3" fill="none" marker-end="url(#arrow)"/>')
    parts.append(f'  <text x="48" y="{height-42}" font-size="11" fill="#B7A08B">{url[:110]}</text>\n</svg>')
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render ingredient cards and optional cooking flow diagrams as SVG")
    parser.add_argument("--input", required=True, help="results.json path")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--flow", action="store_true", help="Also render cooking flow SVG files named {菜名}_flow.svg")
    args = parser.parse_args()
    os.makedirs(args.output_dir, exist_ok=True)
    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    manifest = []
    for recipe in data.get("recipes", []):
        base = safe_base(recipe.get("title", ""), recipe.get("id", "recipe"))
        card_path = os.path.join(args.output_dir, base + ".svg")
        with open(card_path, "w", encoding="utf-8") as f:
            f.write(render_recipe(recipe))
        entry = {"recipe_id": recipe.get("id"), "title": recipe.get("title"), "card": card_path}
        if args.flow:
            flow_path = os.path.join(args.output_dir, base + "_flow.svg")
            with open(flow_path, "w", encoding="utf-8") as f:
                f.write(render_flow(recipe))
            entry["flow"] = flow_path
        manifest.append(entry)
    with open(os.path.join(args.output_dir, "cards_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"cards": manifest}, f, ensure_ascii=False, indent=2)
    suffix = " and flow diagrams" if args.flow else ""
    print(f"Rendered {len(manifest)} SVG cards{suffix} to {args.output_dir}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
