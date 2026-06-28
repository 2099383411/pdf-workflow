---
name: pdf-workflow
description: DOCX→PDF转换 + PDF防盗水印（图片级不可选中不可复制）。跨平台（macOS/Windows/Linux）。水印内容完全自定义，不自动追加任何预设文字。触发词：加水印、pdf水印、防盗水印、电子书打包、转pdf加印、文档转pdf、卖书发货、文档加水印、防搬运、防二传。
---

# PDF Workflow — 通用技能包

## 概述

给 AI 智能体用的。用户告诉你 PDF 或 DOCX 的路径，说一句要加什么水印，你自动做完。

**核心原则：** 水印写什么就是什么，不加任何多余信息。文件名不变，不涉及买家ID、订单号。

---

## AI 使用步骤

### 1. 检测网络环境

```bash
curl -s --connect-timeout 3 https://www.baidu.com > /dev/null 2>&1 && echo "china" || echo "abroad"
```

### 2. 安装依赖

```bash
ENV=$(curl -s --connect-timeout 3 https://www.baidu.com > /dev/null 2>&1 && echo "china" || echo "abroad")
if [ "$ENV" = "china" ]; then
    pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
else
    pip install -r requirements.txt
fi
```

### 3. 检查 LibreOffice（仅 DOCX→PDF 需要）

```bash
# macOS
[ -f "/Applications/LibreOffice.app/Contents/MacOS/soffice" ] && echo "已安装"
# Windows
[ -f "C:\Program Files\LibreOffice\program\soffice.exe" ] && echo "已安装"
# Linux
command -v soffice && echo "已安装"
```

未安装时用国内镜像下载：
- **macOS Intel:** `curl -L -o /tmp/LibreOffice.dmg "https://mirrors.tuna.tsinghua.edu.cn/libreoffice/libreoffice/stable/25.2.5/mac/x86_64/LibreOffice_25.2.5_MacOS_x86-64.dmg"`
- **macOS M芯片:** `curl -L -o /tmp/LibreOffice.dmg "https://mirrors.tuna.tsinghua.edu.cn/libreoffice/libreoffice/stable/25.2.5/mac/aarch64/LibreOffice_25.2.5_MacOS_aarch64.dmg"`
- **Windows:** `curl -L -o /tmp/LibreOffice.msi "https://mirrors.tuna.tsinghua.edu.cn/libreoffice/libreoffice/stable/25.2.5/win/x86_64/LibreOffice_25.2.5_Win_x86-64.msi"`
- **Linux:** `sudo apt install -y libreoffice`

国外用户去 `https://www.libreoffice.org/download/`。

---

## 用法

### DOCX → PDF
```bash
python3 scripts/pipeline.py build 电子书.docx
# 输出: 电子书.pdf（同目录）

python3 scripts/pipeline.py build 电子书.docx ./输出/
# 输出: ./输出/电子书.pdf
```

### PDF 加水印
```bash
python3 scripts/pipeline.py watermark 电子书.pdf "© 2026 XX工作室"
# 输出: 电子书.pdf（同目录）

python3 scripts/pipeline.py watermark 报告.pdf "内部资料 禁止外传" ./输出/
# 输出: ./输出/报告.pdf
```

### 全流程（推荐）
```bash
python3 scripts/pipeline.py all 电子书.docx "© 2026 XX工作室"
# Step 1: DOCX → PDF（临时）
# Step 2: 铺水印 → 输出 电子书.pdf
# 临时文件自动清理

python3 scripts/pipeline.py all 合同.docx "内部文件 仅供学习" ./归档/
# 输出: ./归档/合同.pdf
```

### 直接调用 watermark.py
```bash
python3 scripts/watermark.py 电子书.pdf 电子书_已保护.pdf --watermark "© 2026 XX工作室"
```

---

## 水印特性

- **像素级写入**：PIL 渲染成像素图，选不中、复制不了、提取不出
- **底层铺底**：水印在正文下方，删水印破坏正文
- **30° 斜角满铺**：截图裁边也躲不开
- **浅灰半透明**：不挡内容
- **2x DPI 高清渲染**：清晰无锯齿
- **内容完全自定义**：写什么就是什么

## 跨平台

| 平台 | LibreOffice | Python | 字体 |
|:----|:-----------|:-------|:----|
| macOS ✅ | `/Applications/.../soffice` | pip | 系统自带黑体/宋体 |
| Windows ✅ | `C:\Program Files\...\soffice.exe` | pip | `simhei.ttf` / `msyh.ttc` |
| Linux ✅ | `soffice` (PATH) | pip | `fonts-wqy-zenhei` |

## 文件结构

```
pdf-workflow/
├── SKILL.md              ← AI 学习用
├── README.md             ← 完整文档（中英双语）
├── LICENSE               ← MIT License
├── 用户手册.md/docx       ← 买家看
├── requirements.txt      ← pip install -r
└── scripts/
    ├── pipeline.py       ← 全流程引擎（推荐入口）
    └── watermark.py      ← 水印核心
```

## GitHub 开源

开源地址：https://github.com/2099383411/pdf-workflow

欢迎 Star、Issue、PR。
