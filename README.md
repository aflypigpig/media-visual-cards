# Media Visual Cards

> 暖米纸点阵手绘编辑部风自媒体视觉卡片全链路生产工作流与 Agent Skill。  
> 专为小红书（3:4 竖卡）与微信公众号（2.35:1 封面与 16:9 横卡）打造的高辨识度、成体系、可自动化的配图规范与脚本工具。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## 🎨 样例效果预览

以下 16:9 横版信息图由本 Skill 的暖米纸点阵手绘编辑部风规范直接生成，并通过逐字视觉质检：

![Sample Card](examples/sample-card.png)

---

## 🌟 核心理念与设计语言

在自媒体内容中，配图如果风格割裂、字体杂乱，会大幅拉低文章的说服力与完读率。本工作流基于 **「统一视觉设计语言 + AI 信息图与真实截图分流 + 独立纯文本视觉 QA」**，实现高质量配图工业化交付：

- **纸张质感**：暖米纸底色（`#F7F4ED`）搭配浅灰点阵网格（`#DCD7CD`，步长 26px），柔和不刺眼，兼具手账与杂志编辑部质感。
- **色彩规范**：
  - **主墨线 / 标题**：深炭黑 `#1F2429`
  - **痛点 / 踩坑强调**：朱砂红 `#D94F3D`
  - **解法 / 架构强调**：青墨绿 `#2A8C7A`
  - **系统 / 总控强调**：深海蓝 `#2C5AA0`
  - **商业 / 警告强调**：暖琥珀 `#D9822B`
  - **便签 / 彩蛋提示**：浅黄便签 `#FFF6D6`
- **严禁 AI 重绘真实界面**：软件工作台、真实代码、社媒原推文截图一律通过 Pillow 脚本合成与脱敏，彻底杜绝 AI 重绘 UI 带来的乱码与失真。

---

## 📐 分平台尺寸与双重安全区

| 平台 / 规格 | 推荐尺寸 | 比例 | 核心布局规范 |
|---|---|---|---|
| **小红书图文卡** | `896×1200` | 3:4 竖版 | 封面大字 ≤8 字强停屏感；四周保留呼吸边距；底部预留互动空间 |
| **公众号首图封面** | `1584×672` | 2.35:1 横版 | **双重安全区**：① 核心大字集中在中央 1:1 区域（适配朋友圈/次条方图裁切）；② **底部 22%~25% 保持纯留白/无文字**，防止公众号官方大图消息底栏的白色标题遮挡叠字 |
| **公众号正文插图** | `1376×768` 或 `1600×920` | 16:9 横版 | 适配手机横滑与阅读流，双栏卡片或 2×2 网格布局 |

---

## 📂 仓库结构

```text
media-visual-cards/
├── SKILL.md                          # Agent Skill 完整规约（Claude / Cursor / Agent 编排标准）
├── README.md                         # 项目说明与使用指南
├── LICENSE                           # MIT 许可证
├── examples/
│   └── sample-card.png               # 暖米纸点阵编辑部风 16:9 横版样例卡片
├── references/
│   └── prompt-templates.md           # 经过实测验证的 0 错字 AI 信息图 Prompt 模板库
└── scripts/
    └── compose_editorial_card.py     # Pillow 同系合成、像素级脱敏打码与视觉 QA 脚本
```

---

## 🚀 快速上手

### 1. 环境依赖

```bash
pip install pillow
```

### 2. 使用 CLI 脚本进行截图合成

#### A. 真实社交动态 / 推文卡片合成 (`tweet-card`)
将真实社媒/推文截图与右侧/下方的提炼卡片合成为暖米纸点阵图：

```bash
python3 scripts/compose_editorial_card.py tweet-card --config examples/tweet_spec.json
```

配置示例 (`tweet_spec.json`)：
```json
{
  "source_image": "/path/to/screenshot.png",
  "output_path": "/path/to/output.png",
  "canvas": {
    "width": 1600,
    "height": 920,
    "orientation": "horizontal"
  },
  "source_crop": {
    "box": [0, 0, 800, 600],
    "scale": 1.0
  },
  "badge": {
    "text": "实测避坑",
    "accent": "red"
  },
  "headline": {
    "title": "照着公司建 AI 员工？我踩了大坑",
    "subtitle": "来回传话丢失上下文，效率反而不如从前"
  },
  "takeaways": [
    {
      "pill": "痛点一",
      "accent": "red",
      "text": "按职位细分导致上下文每传一次丢一截。"
    },
    {
      "pill": "解法",
      "accent": "teal",
      "text": "按核心目标留精兵，通过项目群协同共享上下文。"
    }
  ],
  "footer": {
    "pill": "核心结论",
    "text": "不按职位建 Bot，按项目拉群跑！"
  }
}
```

#### B. 真实工作台桌面实拍与隐私脱敏 (`desktop-showcase`)
支持像素级隐私脱敏马赛克 + 底部 3 处局部放大标注卡片：

```bash
python3 scripts/compose_editorial_card.py desktop-showcase --config examples/desktop_spec.json
```

配置示例 (`desktop_spec.json`)：
```json
{
  "source_image": "/path/to/workspace_screenshot.png",
  "output_path": "/path/to/workspace_card.png",
  "canvas": {
    "width": 1600,
    "height": 1060
  },
  "masks": [
    [10, 10, 150, 40, 12],
    [500, 20, 680, 50, 10]
  ],
  "callouts": [
    {
      "crop_box": [50, 200, 250, 350],
      "title": "精简角色",
      "accent": "teal",
      "notes": ["按目标留精兵", "职责无重叠"]
    },
    {
      "crop_box": [300, 200, 600, 350],
      "title": "群组接棒",
      "accent": "navy",
      "notes": ["共享上下文", "不来回传话"]
    }
  ]
}
```

#### C. 独立纯文本视觉质检 (`qa-inspect`)
调用视觉模型对生成图执行逐字检查、排版与脱敏核验（只返回纯文本）：

```bash
python3 scripts/compose_editorial_card.py qa-inspect \
  --prompt "1.逐字抄写图上所有文字；2.检查错别字、漏字、孤立标点换行；3.检查隐私脱敏是否到位；4.给出PASS或FAIL。" \
  card1.png card2.png
```

*(可选：设置环境变量 `GEMINI_IMAGE_MCP_BIN` 指定 MCP 工具路径)*

---

## 🤖 接入 AI Coding / Agent 环境

将本项目作为 Skill 挂载到 Claude Code、Cursor、Agent SDK 或各类智能体框架中：
- 将目录放置在项目的 `skills/media-visual-cards/` 下；
- Agent 在编写图文内容时，将自动读取 `SKILL.md`，执行 **「先定正文、后出图」** 的生产纪律；
- 生成概念与架构图时，自动应用 `references/prompt-templates.md` 中的高精准度提示词模板。

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。
