---
name: food-ingredients-extractor
description: 解析抖音、小红书等社交平台美食教程链接，提取视频语音、画面、图片、正文、字幕中的食材名称、重量/用量和烹饪步骤，按主料、辅料、调味料、其他分类生成菜谱卡片图片，并输出带材料标注的烹饪流程图 SVG；批量处理时输出去重合并与总用量统计。适用于用户提供单个或多个美食教程分享链接、需要整理原材料清单、生成采购清单、菜谱卡片或烹饪流程图的场景。
author: 陆嘉豪
---

# 美食原材料提取助手

解析社交平台美食教程链接，综合链接正文、字幕、OCR、ASR 与视觉线索，提取每道菜的原材料名称、重量/用量和烹饪步骤，生成分类菜谱卡片与烹饪流程图，并在批量输入时输出汇总表。

## 适用输入

- 单个社交平台分享链接。
- 多个链接，按换行分隔。
- 常见平台包括抖音、小红书等；其他平台链接按通用网页解析流程处理。

## 执行流程

1. **规范化链接**
   - 使用 `scripts/extract_ingredients.py --links-file <links.txt> --output-dir <output>` 批量处理链接。
   - 脚本会清理分享口令中的 URL，识别平台类型，并生成每个链接的处理目录。

2. **解析内容素材**
   - 对每个链接获取可访问的网页文本、标题、描述、字幕线索和页面图片线索。
   - 需要登录、反爬或动态交互时，使用 `browser` skill 完成网页打开、登录或内容提取。
   - 需要分析图片、音频或视频时，使用 `analyze_media` skill 完成视觉识别、OCR 或 ASR，并把识别结果保存为结构化文本后交给脚本合并。
   - 严禁在本 Skill 脚本中直接调用其他 skill 的内部脚本、MCP 工具或内部 API。

3. **提取与归一化食材**
   - 从正文、字幕、OCR、ASR、视觉识别文本中抽取“食材名称 + 用量/重量”。
   - 保留原文用量，例如 `200g`、`1勺`、`适量`、`半个`、`少许`。
   - 同一菜谱内同名食材合并展示，无法可靠换算的用量保留原表达。

4. **分类输出**
   - 默认分类为：主料、辅料、调味料、其他。
   - 使用内置分类词表做初步判断；不确定时放入“其他”。
   - 可在输出 JSON 中人工修正后，重新执行渲染。

5. **生成菜谱卡片图片与烹饪流程图**
   - 使用 `scripts/render_cards.py --input <result.json> --output-dir <cards>` 渲染 SVG 原材料卡片。
   - 需要烹饪流程图时添加 `--flow`：`scripts/render_cards.py --input <result.json> --output-dir <cards> --flow`。
   - 原材料卡片风格：白底、暖橙与绿色点缀、分类清晰、菜谱卡片版式。
   - 流程图风格：与菜谱卡片一致的白底暖色系；每个步骤节点包含“步骤名称 + 所需材料列表”，用箭头体现先后顺序。
   - 流程图输出文件名固定为 `output/cards/{菜名}_flow.svg`。
   - SVG 可直接作为图片交付；如用户明确需要 PNG，可用浏览器或 HTML 渲染方式导出。

6. **批量汇总统计**
   - 多链接输入时，脚本额外生成 `summary.csv` 和 `summary.json`。
   - 汇总维度包括食材名称、分类、出现菜谱数、可累加标准重量、不可累加原始用量列表。

## 常用命令

准备链接文件，每行一个分享链接，然后运行：

```bash
python3 scripts/extract_ingredients.py --links-file links.txt --output-dir output
python3 scripts/render_cards.py --input output/results.json --output-dir output/cards --flow
```

如果已有外部解析结果，可跳过链接抓取，直接使用：

```bash
python3 scripts/extract_ingredients.py --links-file links.txt --output-dir output --metadata-file parsed_content.json
python3 scripts/render_cards.py --input output/results.json --output-dir output/cards
```

`parsed_content.json` 格式见 `references/input-output-schema.md`。

## 输出文件

- `results.json`：每个链接的结构化原材料清单。
- `summary.json`：批量汇总统计。
- `summary.csv`：适合表格查看的批量汇总。
- `cards/*.svg`：每个链接对应一张菜谱原材料卡片图片。
- `cards/{菜名}_flow.svg`：每个链接对应一张烹饪流程图，步骤节点中标注所需材料。

## 质量要求

- 食材名称优先使用中文常见名，如“生抽”“鸡蛋”“低筋面粉”。
- 用量不要强行换算；只有明确单位可安全换算时才统计标准重量。
- 抽取结果存在不确定性时，在 `confidence` 字段标记为 `low`，并把依据写入 `evidence`。
- 链接解析失败时，为该链接保留失败记录，不影响其他链接继续处理。

## 详细参考

- `references/input-output-schema.md`：输入、解析内容、输出 JSON 与汇总表字段说明。
- `references/platform-processing.md`：各平台链接处理建议和异常处理策略。
- `references/ingredient-normalization.md`：食材抽取、分类、单位归一化与汇总规则。
