# life_better_skills

An AI skills set which I want to use it to make life better.

本仓库收录了一组让生活更美好的 AI Skills，每个 Skill 聚焦一个具体的生活场景，开箱即用。

---

## �� Skills 列表

| Skill 名称 | 适用场景 | 入口文档 |
|---|---|---|
| �� **food-ingredients-extractor** | 美食教程链接 → 原材料清单 + 烹饪流程图 | [SKILL.md](./food-ingredients-extractor/SKILL.md) |

---

## �� food-ingredients-extractor（美食原材料提取助手）

### 功能简介

解析 **抖音、小红书** 等社交平台美食教程链接，综合视频语音 (ASR)、画面 OCR、正文、字幕、图片等多模态线索，自动提取每道菜的：

- ✅ **原材料名称 + 重量/用量**（保留 `200g` / `1勺` / `适量` 等原文表达）
- ✅ **按主料 / 辅料 / 调味料 / 其他** 四类自动归一
- ✅ **逐步烹饪流程**（步骤名称 + 该步所需材料）
- ✅ **菜谱卡片图片**（白底暖橙绿配色 SVG）
- ✅ **烹饪流程图 SVG**（节点带材料标注 + 箭头连接）
- ✅ **批量汇总**（多链接去重合并 + 总用量统计）

### 适用场景

- 看到抖音/小红书的菜谱视频，想一键整理出 **采购清单**
- 想把刷到的多个菜谱 **批量汇总** 成一周买菜清单
- 想生成 **可分享的菜谱卡片图片** / **烹饪流程图**
- 想把零散的视频教程沉淀为 **结构化菜谱知识库**

### 输出示例

> 以抖音 [@村驴](https://v.douyin.com/MkpzOBF-qts/) 的《好吃到跺脚的辣椒酱牛肉》为例，在提供分享链接后，Skill 自动输出以下两张图片：

| 原材料卡片 | 烹饪流程图 |
|:---:|:---:|
| ![辣椒酱牛肉-原材料卡片](./food-ingredients-extractor/assets/辣椒酱牛肉_card.png) | ![辣椒酱牛肉-烹饪流程](./food-ingredients-extractor/assets/辣椒酱牛肉_flow.png) |
| 按 **主料 / 辅料 / 调味料 / 其他** 分类呈现，清晰一目了然 | 从「食材准备」到「收汁装盘」，每步标注所需材料 |

### 目录结构

```
food-ingredients-extractor/
├── SKILL.md                              # Skill 主文档（执行流程、命令、输出格式）
├── scripts/
│   ├── extract_ingredients.py            # 链接解析 + 食材抽取主脚本
│   └── render_cards.py                   # 菜谱卡片 / 流程图 SVG 渲染脚本
└── references/
    ├── input-output-schema.md            # 输入输出 JSON Schema 定义
    ├── platform-processing.md            # 各平台链接处理策略
    └── ingredient-normalization.md       # 食材归一化与单位换算规则
```

### 快速开始

**1. 准备链接文件** `links.txt`（每行一个分享链接）：

```
https://v.douyin.com/MkpzOBF-qts/
https://www.xiaohongshu.com/explore/xxxxxx
```

**2. 提取原材料 + 烹饪步骤**：

```bash
python3 food-ingredients-extractor/scripts/extract_ingredients.py \
  --links-file links.txt \
  --output-dir output
```

**3. 渲染菜谱卡片 + 流程图**：

```bash
python3 food-ingredients-extractor/scripts/render_cards.py \
  --input output/results.json \
  --output-dir output/cards \
  --flow
```

### 输出文件

| 文件 | 说明 |
|---|---|
| `output/results.json` | 每个链接的结构化原材料清单与步骤 |
| `output/summary.json` / `summary.csv` | 多链接的食材汇总统计 |
| `output/cards/{菜名}.svg` | 菜谱原材料卡片图片 |
| `output/cards/{菜名}_flow.svg` | 烹饪流程图（步骤节点带材料标注） |

### 质量保证

- 食材名称优先使用 **中文常见名**（如「生抽」「低筋面粉」）
- 不强行换算用量，仅在单位明确时统计标准重量
- 抽取不确定时在 `confidence` 字段标记 `low`，并在 `evidence` 中保留依据
- 单链接失败 **不影响** 批量任务中其他链接继续处理

---

## �� License

MIT
