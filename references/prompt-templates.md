# Prompt 模板库（暖米纸点阵手绘编辑部风）

以下模板均基于实测一次过审（0 错字、高辨识度）的提示词沉淀。调用 Gemini 图像 MCP 的 `generate_image` 时，建议传 `model: "gemini-3.1-flash-image"` 与 `return_image: false`，并将 `{占位符}` 替换为已定稿的精准短句。

---

## 1. 公共视觉底座（每条 Prompt 开头固定保留）

```text
Editorial hand-drawn infographic style on warm off-white cream paper background (#F7F4ED) with subtle light gray dot-grid texture (#DCD7CD). Crisp charcoal ink outlines (#1F2429), vermilion red (#D94F3D) for pain/pitfall accents, teal green (#2A8C7A) for solutions, deep navy (#2C5AA0) for structure, warm amber (#D9822B) for warnings, pale yellow (#FFF6D6) for sticky notes. Ultra-sharp, crisp simplified Chinese typography, generous whitespace, zero gibberish, zero typos, zero watermarks.
```

---

## 2. 公众号 2.35:1 横版封面（双重安全区：防 1:1 裁切 + 防底栏叠字）

```text
A wide horizontal 21:9 editorial hand-drawn cover banner for a WeChat Official Account article. Warm off-white cream paper background (#F7F4ED) with subtle light gray dot-grid texture. Clean, bold hand-drawn black ink editorial illustration style with vermilion red (#D94F3D) and teal green (#2A8C7A) accents.
CRITICAL SAFE-ZONE LAYOUT: Place all text strictly inside the upper-center 1:1 safe box (vertically centered slightly above the midpoint), and keep the bottom 25% of the entire canvas completely clean empty dot-grid paper with ZERO text or graphics (reserved for WeChat's bottom title overlay).
In the center safe zone, crisp bold dark charcoal Chinese headline on two lines:
- Line 1: '{主标题第一行，如：配了8个AI员工}'
- Line 2: '{主标题第二行，如：大半在吃灰？}' with a vermilion red hand-drawn underline beneath key pain words.
Keep subtitle concise right beneath Line 2 (still above the bottom 25% blank strip): '{极简副标，可省略}'.
On the far left margin, minimal muted-red hand-drawn doodle representing the pain point; on the far right margin, minimal teal-green hand-drawn doodle representing the streamlined solution. Generous breathing room, razor-sharp simplified Chinese text, zero typos, zero watermarks.
```

---

## 3. 小红书 3:4 竖版高冲击封面（大字 ≤8 字）

```text
A vertical 3:4 editorial hand-drawn cover card for Xiaohongshu. Warm cream dot-grid paper (#F7F4ED), crisp charcoal ink (#1F2429), vermilion red (#D94F3D) and teal green (#2A8C7A) highlights.
Top small rounded pill badge: '{场景标签，如：Orca 实测避坑}'.
Giant bold centered two-line Chinese headline (total <= 8 chars):
- Line 1: '{如：8个员工，}'
- Line 2: '{如：6个吃灰？}' with bold vermilion hand-drawn underline.
Clean subtitle below: '{副标15字内}'.
Bottom half: minimal side-by-side hand-drawn sketch contrasting messy chaos (left, red) vs clean streamlined workflow (right, teal). Ultra-clean simplified Chinese typography, generous margin padding, zero typos, zero watermarks.
```

---

## 4. 两头踩坑 / 左右对比卡（公众号 16:9 / 小红书 3:4）

```text
A clean {16:9 horizontal | 3:4 vertical} hand-drawn editorial infographic comparing two mistakes on warm cream dot-grid paper (#F7F4ED), crisp charcoal ink lines (#1F2429).
Top centered bold Chinese title: '{主标题，如：一上来就踩的两脚大坑}'.
Two equal rounded hand-drawn cards separated by a subtle 'VS' badge:
- Card 1 (vermilion red header pill): '{坑一标题}'. Simple hand-drawn diagram illustrating '{画面元素1}'. Bullet callouts: '• {要点1}' and '• {要点2}'.
- Card 2 (warm amber header pill): '{坑二标题}'. Simple hand-drawn diagram illustrating '{画面元素2}'. Bullet callouts: '• {要点3}' and '• {要点4}'.
Bottom centered hand-drawn takeaway banner: '{一句话结论}'.
Ultra-legible simplified Chinese typography, generous padding, zero typos, zero extra text, zero watermarks.
```

---

## 5. 极简架构 + 拉群协同图（公众号 16:9 / 小红书 3:4）

```text
A clean {16:9 horizontal | 3:4 vertical} hand-drawn editorial architecture diagram on warm cream dot-grid paper (#F7F4ED) with crisp charcoal ink lines (#1F2429), teal green (#2A8C7A), deep navy (#2C5AA0), and warm amber (#D9822B) accents.
Top centered bold Chinese title: '{标题，如：推倒重构：1总控 + 5精兵，按项目拉群}'.
Two clean panels connected by a teal arrow labeled '{转换箭头文案}':
- Panel 1 titled '{左/上区标题}': top navy box '{总控节点}' branching cleanly into labeled rows: {逐行写明线名与精确角色名}.
- Panel 2 titled '{右/下区标题}': clean hand-drawn group chat window cards: {逐个写明群名与群成员胶囊标签}.
Bottom centered teal pill banner: '{底栏核心价值句}'.
Exact simplified Chinese spelling, zero extra or missing characters, generous whitespace, zero watermarks.
```

---

## 6. 多模型长板分工矩阵 + 底部便签彩蛋（公众号 16:9 / 小红书 3:4）

```text
A clean {16:9 horizontal | 3:4 vertical} hand-drawn editorial infographic showing multi-model allocation by strength on warm cream dot-grid paper (#F7F4ED), crisp charcoal ink lines (#1F2429).
Top centered bold Chinese title: '{标题，如：不搞全家桶一刀切：按模型长板配角色}'.
A neat 2x2 grid of 4 rounded hand-drawn cards with distinct color-coded header pills:
- Card 1 (terracotta pill): header '{模型1}', role '{角色1}', body '{理由1}'.
- Card 2 (teal green pill): header '{模型2}', role '{角色2}', body '{理由2}'.
- Card 3 (sky blue pill): header '{模型3}', role '{角色3}', body '{理由3}'.
- Card 4 (royal purple pill): header '{模型4}', role '{角色4}', body '{理由4}'.
At the bottom, a clean pale yellow hand-drawn sticky note banner (#FFF6D6) with a tiny pin icon reading: '{PS彩蛋文案}'.
Exact spelling of every English model name and Chinese character, generous padding, zero typos, zero watermarks.
```
