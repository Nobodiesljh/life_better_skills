# 输入输出 Schema

## 链接输入

文本文件，每行一个链接。允许同一行包含分享文案，脚本会提取其中第一个 URL。

```text
https://www.douyin.com/video/...
复制这条小红书链接打开 App https://www.xiaohongshu.com/explore/...
```

## parsed_content.json

当外部流程已经完成网页解析、ASR、OCR 或视觉识别时，使用此文件传入结构化素材。

```json
{
  "items": [
    {
      "url": "https://example.com/post/1",
      "title": "番茄牛腩教程",
      "author": "美食博主",
      "text": "牛腩500g，番茄2个，姜3片，生抽2勺...",
      "asr_text": "先准备牛腩五百克...",
      "ocr_text": "牛腩 500g\n番茄 2个",
      "vision_text": "画面中出现牛腩、番茄、葱姜",
      "images": ["https://..."]
    }
  ]
}
```

## results.json

```json
{
  "recipes": [
    {
      "id": "recipe_001",
      "url": "https://example.com/post/1",
      "platform": "douyin",
      "title": "番茄牛腩教程",
      "author": "美食博主",
      "status": "ok",
      "ingredients": [
        {
          "name": "牛腩",
          "amount": "500g",
          "quantity": 500,
          "unit": "g",
          "category": "主料",
          "confidence": "high",
          "evidence": "正文/字幕提到：牛腩500g"
        }
      ],
      "errors": []
    }
  ]
}
```

## summary.csv 字段

| 字段 | 说明 |
|---|---|
| name | 食材名称 |
| category | 分类 |
| recipe_count | 出现的菜谱数量 |
| total_quantity | 可累加的标准数量 |
| unit | 标准单位 |
| raw_amounts | 不可累加或原始用量表达 |
| recipe_titles | 出现在哪些菜谱中 |
