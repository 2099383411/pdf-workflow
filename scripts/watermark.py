#!/usr/bin/env python3
"""
PDF 防盗水印工具 — 通用版
用法: python3 watermark.py <源PDF> <输出PDF> [--watermark "水印文字"]

示例:
  python3 watermark.py 电子书.pdf 电子书_已保护.pdf --watermark "© 2026 XX工作室"
  python3 watermark.py 报告.pdf ./输出/报告_已保护.pdf --watermark "内部资料 禁止外传"

说明:
  - --watermark 写什么就是什么，不自动追加任何额外文字
  - 不传 --watermark 则默认显示 © 年份
"""

import sys, os, argparse, tempfile
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfWriter, PdfReader
from datetime import datetime

# ============================================================
# 字体配置（跨平台：macOS / Linux / Windows）
# ============================================================
FONT_CANDIDATES = [
    # macOS
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/STHeiti Medium.ttc", 1),
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 0),
    # Linux
    ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    # Windows
    ("C:/Windows/Fonts/simhei.ttf", 0),
    ("C:/Windows/Fonts/msyh.ttc", 0),
    ("C:/Windows/Fonts/simsun.ttc", 0),
]

def find_font():
    """自动检测可用的中文字体，返回 (路径, 索引)"""
    for fp, idx in FONT_CANDIDATES:
        if not os.path.exists(fp):
            continue
        try:
            font = ImageFont.truetype(fp, 28, index=idx)
            bbox = font.getbbox('你好')
            if bbox and bbox[2] > 28:
                return fp, idx
        except Exception:
            continue
    try:
        import subprocess
        result = subprocess.run(['fc-list', ':lang=zh'], capture_output=True, text=True, timeout=5)
        if result.stdout:
            first = result.stdout.strip().split('\n')[0].split(':')[0]
            if os.path.exists(first):
                return first, 0
    except Exception:
        pass
    raise FileNotFoundError(
        "未找到中文字体。\n"
        "  macOS: 自带黑体/宋体，无需安装\n"
        "  Linux: sudo apt install fonts-wqy-zenhei\n"
        "  Windows: 自带 simhei.ttf / msyh.ttc"
    )

# ============================================================
# 主流程
# ============================================================
def add_watermark(src_pdf, output_pdf, watermark_text=""):
    """给 PDF 添加水印
    参数:
      src_pdf: 源PDF路径
      output_pdf: 输出PDF路径
      watermark_text: 水印文字（写什么就是什么，不追加额外信息）
    """
    PW, PH = A4
    DPI = 2
    text = watermark_text if watermark_text else f"\u00a9 {datetime.now().year}"
    if not text.strip():
        print("Warning: 水印文字为空，跳过")
        return 0, 0

    font_path, font_idx = find_font()
    font_size = 28 * DPI
    pil_font = ImageFont.truetype(font_path, font_size, index=font_idx)

    lines = text.split('\n')
    line_heights = [pil_font.getbbox(l)[3] - pil_font.getbbox(l)[1] for l in lines]
    text_h = sum(line_heights) + (len(lines) - 1) * 8 * DPI
    text_w = max(pil_font.getbbox(l)[2] - pil_font.getbbox(l)[0] for l in lines)

    padding = 40 * DPI
    tile = Image.new('RGBA', (text_w + padding * 2, text_h + padding), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    y = padding // 2
    for li, line in enumerate(lines):
        draw.text((padding, y), line, font=pil_font, fill=(210, 210, 210, 55))
        y += line_heights[li] + 8 * DPI
    tile = tile.rotate(30, expand=True, resample=Image.BICUBIC)

    img_w, img_h = int(PW * DPI), int(PH * DPI)
    full = Image.new('RGBA', (img_w, img_h), (0, 0, 0, 0))
    tw, th = tile.size
    sx, sy = tw + 60 * DPI, th + 50 * DPI

    for x in range(-tw, img_w + tw, sx):
        for y in range(-th, img_h + th, sy):
            col = (x + tw) // sx
            y_off = sy // 2 if col % 2 == 1 else 0
            full.paste(tile, (x, y + y_off), tile)

    overlay = full.resize((int(PW), int(PH)), Image.LANCZOS)
    overlay_path = os.path.join(tempfile.gettempdir(), "_wm_overlay.png")
    overlay.save(overlay_path, format='PNG')

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.drawImage(overlay_path, 0, 0, width=PW, height=PH, mask='auto')
    c.showPage()
    c.save()
    buf.seek(0)
    wm_page = PdfReader(buf).pages[0]

    reader = PdfReader(src_pdf)
    writer = PdfWriter()

    for i in range(len(reader.pages)):
        page = reader.pages[i]
        page.merge_page(wm_page, over=False)
        writer.add_page(page)

    os.makedirs(os.path.dirname(os.path.abspath(output_pdf)), exist_ok=True)
    try:
        writer.compress_content_streams = True
    except AttributeError:
        pass
    with open(output_pdf, 'wb') as f:
        writer.write(f)

    os.remove(overlay_path)
    return len(reader.pages), os.path.getsize(output_pdf)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="PDF 防盗水印工具 — 通用版")
    parser.add_argument("src_pdf", help="源 PDF 文件路径")
    parser.add_argument("output_pdf", help="输出 PDF 文件路径")
    parser.add_argument("--watermark", "-w", default="", help="水印文字，写什么就是什么（默认显示 © 年份）")
    args = parser.parse_args()

    text = args.watermark if args.watermark else f"\u00a9 {datetime.now().year}"
    print(f"源文件: {args.src_pdf}")
    print(f"输出: {args.output_pdf}")
    print(f"水印: {text}")
    print("处理中...")

    pages, size = add_watermark(args.src_pdf, args.output_pdf, text)

    display = f"\n\u2713 完成: {pages} \u9875 {size/1024:.0f} KB"
    print(display)
    print(f"  水印: {text}")
    print(f"  防盗: \u56fe\u7247\u6c34\u5370 + \u5e95\u5c42\u94fa\u5e95 + \u4e0d\u53ef\u9009\u4e2d")
