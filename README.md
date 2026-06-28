# PDF Workflow — DOCX to PDF Converter & Watermark Tool

**让 AI 智能体帮你完成文档转 PDF + 防盗水印全流程。**  
*Let your AI agent handle DOCX→PDF conversion and anti-piracy watermarking in one command.*

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-macOS%20|%20Linux%20|%20Windows-lightgrey.svg)](#)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **DOCX → PDF** | High-fidelity conversion via LibreOffice, preserves Chinese typography |
| **Pixel-level Watermark** | Rendered as bitmap — unselectable, uncopyable, unextractable in any PDF reader |
| **Underlay Mode** | Watermark sits *below* text; removing it damages the page content |
| **Full-coverage Grid** | 30° tiled pattern, cropping edges won't remove it |
| **Custom Text** | Write anything — copyright notices, internal document marks, buyer info |
| **Cross-platform** | macOS / Windows / Linux — automatic font detection for Chinese characters |
| **AI-ready** | SKILL.md included — tell your AI agent the folder path and it learns autonomously |

---

## 🚀 Quick Start

### One-line Full Pipeline

```bash
# Convert DOCX to PDF and add watermark in one step
python3 scripts/pipeline.py all 电子书.docx "© 2026 My Studio"

# Specify output directory
python3 scripts/pipeline.py all 合同.docx "内部资料 禁止外传" ./归档/
```

### Step by Step

```bash
# 1. DOCX → PDF
python3 scripts/pipeline.py build 电子书.docx

# 2. PDF → Watermarked PDF
python3 scripts/pipeline.py watermark 电子书.pdf "© 2026 My Studio"
```

### Directly Use watermark.py

```bash
python3 scripts/watermark.py input.pdf output.pdf --watermark "© 2026 My Studio"
```

### Output Rules

| Input | Command | Output |
|-------|---------|--------|
| `电子书.docx` | `build 电子书.docx` | `电子书.pdf` (same name, .pdf only) |
| `电子书.pdf` | `watermark 电子书.pdf "文字" ./out/` | `./out/电子书.pdf` (same name) |
| `电子书.docx` | `all 电子书.docx "文字"` | `电子书.pdf` (converted + watermarked) |

---

## 🔧 Installation

### Prerequisites

- **Python 3.8+**
- **LibreOffice** (only needed for DOCX→PDF conversion; skip if you only watermark existing PDFs)

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt

# Domestic mirror (China):
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### 2. Install LibreOffice (Optional — only for DOCX→PDF)

| Platform | Download |
|----------|----------|
| **macOS** | `https://mirrors.tuna.tsinghua.edu.cn/libreoffice/libreoffice/stable/25.2.5/mac/aarch64/` (M芯片) / `x86_64/` (Intel) |
| **Windows** | `https://mirrors.tuna.tsinghua.edu.cn/libreoffice/libreoffice/stable/25.2.5/win/x86_64/` |
| **Linux** | `sudo apt install -y libreoffice` |

Or download from the [official site](https://www.libreoffice.org/download/).

---

## 💧 Watermark Details

### How It Works

1. **PIL renders** your text as a bitmap tile at 2x DPI
2. Tile is **rotated 30°** and **tiled across the page** in a staggered grid
3. The overlay image is **merged into every page** using `pypdf` with `over=False` (underlay mode)
4. Result: readers see the watermark but **cannot select, copy, or extract** it

### What It Looks Like

```
┌──────────────────────────────┐
│  ╱  © 2026 My Studio   ╱    │  ← 30° rotated, semi-transparent
│ ╱  购买者: 张三 | 订单: 001 ╱ │    light gray, below text
│╱  禁止转载传播          ╱    │
│     ╱  © 2026...   ╱        │  ← staggered grid, cropping
│    ╱              ╱         │    edges won't remove it
└──────────────────────────────┘
```

---

## 🤖 For AI Agents

This project includes `SKILL.md` — a self-contained instruction file designed for AI agents (QwenPaw, Cursor, Claude Code, etc.).

**Give your AI agent one instruction:**

> My skill is at `~/Desktop/pdf-workflow/`, read the SKILL.md and learn it.

The AI will:
1. Read SKILL.md to understand capabilities
2. Detect network environment (China/abroad) for optimal download mirrors
3. Install dependencies
4. Execute your commands

**Example conversation:**
```
User: 帮我把 合同.docx 转成 PDF 加水印，水印写 "内部资料 请勿外传"
AI: 好的，我先检查环境... 已安装 LibreOffice，已安装依赖。
    正在转换... PDF 已生成。正在加水印... 完成！
    输出文件: ./合同.pdf
```

---

## 🖥 Platform Support

| Platform | LibreOffice | Python | Font Detection |
|----------|-------------|--------|----------------|
| macOS    | `/Applications/.../soffice` | ✅ pip | STHeiti / Songti (built-in) |
| Windows  | `C:\Program Files\...\soffice.exe` | ✅ pip | simhei.ttf / msyh.ttc |
| Linux    | `soffice` (PATH) | ✅ pip | fonts-wqy-zenhei (apt install) |

Font detection is fully automatic: the script tests each candidate and verifies Chinese glyph rendering before use.

---

## 📁 Project Structure

```
pdf-workflow/
├── SKILL.md              ← AI agent instructions (read this first)
├── README.md             ← This file
├── LICENSE               ← MIT License
├── requirements.txt      ← pip install -r
├── 用户手册.md            ← User manual (Chinese)
├── 用户手册.docx          ← User manual (Word format)
└── scripts/
    ├── pipeline.py       ← Main entry: build / watermark / all
    └── watermark.py      ← Core watermark engine
```

---

## 📄 License

MIT License. Free to use, modify, and distribute.

---

## 🙋 FAQ

**Q: Can I watermark an existing PDF without installing LibreOffice?**  
A: Yes. `pipeline.py watermark` only needs Python + the watermark script. LibreOffice is only for DOCX→PDF.

**Q: Does it work with scanned PDFs?**  
A: The watermark is overlaid on every page, including scanned image-based pages.

**Q: Can I batch process multiple files?**  
A: Not directly, but you can easily script it: `for f in *.docx; do python3 pipeline.py all "$f" "Watermark"; done`

**Q: What if I don't have a Chinese font?**  
A: The script detects fonts automatically. On Linux you may need `sudo apt install fonts-wqy-zenhei`.
