---
name: media-visual-cards
description: 暖米纸点阵手绘编辑部风自媒体视觉卡片全链路生产规范（小红书 3:4 竖卡、公众号 2.35:1 安全区封面与 16:9 横卡）。覆盖先定正文后出图、AI 信息图生成、真实截图 Pillow 同系合成与像素级脱敏打码、方案 B 图片隔离及逐字视觉 QA。
---

# Media Visual Cards（暖米纸点阵手绘编辑部风）

专用于小红书、微信公众号等实战与方法论类图文内容的视觉配图全链路生产。通过 **「统一视觉设计语言 + AI 信息图与真实截图分流 + 独立纯文本视觉 QA」**，保证整篇图文零割裂、零错别字、零隐私泄漏。

---

## 一、流程硬红线（执行前必读）

1. **先定正文，后出图**：默认先在正文 Markdown 中留空配图占位，**等老板确认正文最终定稿后再统一生成/合成配图**（除非老板明确单独指令提前生图）。
2. **图片与主聊天隔离（方案 B 护栏，Gemini 兼容）**：
   - 生图调用 Gemini 图像 MCP 的 `generate_image`（推荐 `model: "gemini-3.1-flash-image"`），**必须显式传 `return_image: false`**，只把路径、尺寸和文字说明带回主聊天。
   - **严禁使用 `Read` 打开任何 PNG/JPEG/WebP 文件**，严禁把图片字节或 base64 塞入主聊天上下文。
   - 视觉质检一律调用 `inspect_images`（参数为 **`paths`**，字符串或路径数组，**不是** `image_paths`）+ `prompt`，只接收纯文本分析。
   - 尺寸、存在性、格式校验用 Python/Pillow（纯文字 stdout）。
   - 公司机密/敏感截图严禁发往外部视觉模型。
3. **真实 UI / 推文禁止 AI 重画**：软件工作台、聊天界面、社媒原推文截图**一律走本 Skill 的 Pillow 脚本合成**，严禁让 AI 重绘真实界面（防乱码、防失真、防隐私失控）。
4. **单篇附件隔离**：所有成品 PNG 严格落盘至独立附件目录（如 `attachments/media/${篇名}/`，小红书篇与公众号篇独立分目录，命名不出现 `.png.png` 双后缀），笔记内用标准 Wikilink `![[文件名.png]]` 引用。

---

## 二、统一视觉设计语言（Visual Design Tokens）

整篇所有 AI 生成卡与 Pillow 合成卡必须共用同一套配色与材质配方：

| 要素 | 规范值 | 用途说明 |
|---|---|---|
| **底板颜色** | `#F7F4ED`（暖米纸底） | 柔化屏幕刺眼感，呈现手账/编辑部质感 |
| **底板纹理** | `#DCD7CD` 浅灰点阵网格（间距 ~26px） | 统一所有 AI 图与 Pillow 合成图的纸张质感 |
| **主墨线 / 正文** | `#1F2429`（深炭黑） | 标题、手绘边框线、主要说明文字 |
| **次级文字** | `#646C74`（中冷灰） | 副标题、图注、辅助解释 |
| **痛点 / 踩坑强调** | `#D94F3D`（朱砂红） | 翻车对比、反差数字下划线、红框标签 |
| **解法 / 架构强调** | `#2A8C7A`（青墨绿） | 极简方案、拉群箭头、正向结论条 |
| **系统 / 总控强调** | `#2C5AA0`（深海蓝） | 总控角色、系统框架、自动化面板 |
| **商业 / 警告强调** | `#D9822B`（暖琥珀） | 经营/商业化线、二号踩坑提示 |
| **彩蛋 / PS 便签** | `#FFF6D6`（浅黄便签纸） | 底部顺手推荐（如工具安利、额外提醒） |
| **Pillow 中文字体** | `PingFang SC`（优先）→ `Hiragino Sans GB` | macOS 原生高清无锯齿渲染 |

---

## 三、分平台尺寸与安全区规范

| 平台与用途 | 目标比例 | 推荐像素尺寸 | 关键构图与安全区要求 |
|---|---|---|---|
| **小红书全套图文卡** | `3:4` 竖卡 | `896×1200`（或 `900×1200`） | 封面主大字 ≤8 字高冲击；四周留足边距；避免敏感词/粗口 |
| **公众号首图封面** | `2.35:1` 横版 | `1584×672`（或 `1410×600`） | **双重安全区**：① 核心大字稳居中央 `1:1` 区域（朋友圈/次条方图裁切不丢字）；② **底部 ~22% 高度保持纯留白/无文字**，防止公众号大图消息底栏自动叠加的白色文章标题压字重影 |
| **公众号正文插图** | `16:9` / `16:10` 横卡 | `1376×768` / `1600×920` / `1600×1060` | 手机端横滑/阅读不霸屏，左右双栏或 2×2 网格信息密度最高 |

---

## 四、两类出图执行分流

### 类型 A：纯概念 / 封面 / 对比 / 架构 / 模型矩阵 → `Gemini Image MCP (generate_image)`
- 模型：`gemini-3.1-flash-image`
- 必传参数：`return_image: false`
- Prompt 写法详见 `references/prompt-templates.md`（务必把每一个中文词、英文模型名、数字口径精确写进引号，杜绝模糊发挥；生成后移动/重命名为干净单后缀 `.png`）。

### 类型 B：真实推文 / 软件桌面 / App 界面实拍 → `scripts/compose_editorial_card.py`
使用本 Skill 内置的 Pillow 合成脚本，支持 JSON 配置驱动，一键生成与 AI 卡片 100% 同系的暖米纸点阵图：

```bash
# 1) 真实推文/帖文 + 右侧（或下方）提炼卡片
python3 skills/media-visual-cards/scripts/compose_editorial_card.py tweet-card --config /tmp/tweet_spec.json

# 2) 真实桌面/界面实拍 + 像素级隐私马赛克 + 底部 3 处局部放大标注卡
python3 skills/media-visual-cards/scripts/compose_editorial_card.py desktop-showcase --config /tmp/desktop_spec.json

# 3) 批量视觉 QA（自动生成临时轻量 JPEG 送检 gemini-image-mcp，纯文本输出并清理临时文件）
python3 skills/media-visual-cards/scripts/compose_editorial_card.py qa-inspect \
  --model gemini-3.7-flash \
  --prompt "1.逐字抄写图上所有文字；2.检查错别字、漏字、孤立标点换行或截断；3.给出PASS或FAIL。" \
  /abs/path/to/card1.png /abs/path/to/card2.png
```

> 隐私脱敏铁律：真实桌面/账号截图务必在 `masks` 中列出所有含个人路径、中转前缀、本机名、私人头像、Token/Key 的像素框 `[x0, y0, x1, y1, block_size]`，并在 QA 环节单独核验**无漏打码、且未误遮正常 UI 文字**。

---

## 五、交付前强制视觉 QA 检查清单

每张成品图（无论 AI 生成还是 Pillow 合成）交付前**必须全部通过**以下 5 项检查，不通过立刻重绘/微调，绝不带病交付：

1. **逐字抄写核验**：中文无错别字、无漏字/多字、无笔画粘连乱码；英文品牌/模型名（如 `Orca`、`Claude Opus 5.5`、`GPT 6.2 Sol`、`Gemini 4 Neon`、`Stitch`）100% 拼写准确。
2. **口径一致核验**：图上的 Bot 数量、角色名、回滚行数等数字与定稿正文 100% 对齐，绝不前后穿帮。
3. **版面与安全区核验**：无文字溢出边框、无孤立标点单起一行、无重叠截断；公众号封面确认中央 `1:1` 安全区完整且底部无文字与微信标题栏冲突。
4. **隐私脱敏核验**（实拍图必查）：主图及所有局部放大卡中均无未打码的个人标识，且周边正常文字完好。
5. **QA 性能提示**：若直接调用 MCP `inspect_images` 遇到大 PNG 超时或仅回传 `structuredContent` 摘要，优先使用 `scripts/compose_editorial_card.py qa-inspect`（转轻量 JPEG + `gemini-3.7-flash` 经 `gemini-image-mcp` 读取 `content[0].text` 完整纯文本分析，可通过 `GEMINI_IMAGE_MCP_BIN` 自定义二进制路径，约 10–25 秒/张）。
