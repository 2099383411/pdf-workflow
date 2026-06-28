#!/usr/bin/env python3
"""
PDF Workflow — 全流程引擎（通用版）

用法:
  python3 pipeline.py build    <输入.docx> [输出目录]           # DOCX → PDF
  python3 pipeline.py watermark <源PDF> <水印文字> [输出目录]   # PDF 加水印
  python3 pipeline.py all      <输入.docx> <水印文字> [输出目录] # 全流程

示例:
  python3 pipeline.py build 合同.docx
  python3 pipeline.py build 合同.docx ./输出/
  python3 pipeline.py watermark 电子书.pdf "© 2026 XX工作室"
  python3 pipeline.py watermark 报告.pdf "内部资料 禁止外传" ./输出/
  python3 pipeline.py all 电子书.docx "© 2026 XX工作室 | 仅供购买者使用"
  python3 pipeline.py all 合同.docx "内部文件 禁止传播" ./归档/

水印特性:
  - 像素级写入，PDF阅读器选不中、复制不了、提取不出
  - 铺在文本底层，不影响阅读，删水印会破坏正文
  - 30度斜角满铺，截图裁边也躲不开
  - 浅灰半透明，不挡内容
  - 水印写什么就是什么
"""

import sys, os, subprocess, shutil, tempfile
from pathlib import Path


def docx_to_pdf(docx_path, output_dir=None):
    """调用 LibreOffice 将 DOCX 转换为 PDF"""
    if not os.path.exists(docx_path):
        print(f"Error: 找不到文件: {docx_path}")
        return None

    soffice = None
    if sys.platform == "darwin":
        mac_path = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
        if os.path.exists(mac_path):
            soffice = mac_path
    elif sys.platform == "win32":
        win_paths = [
            "C:\\Program Files\\LibreOffice\\program\\soffice.exe",
            "C:\\Program Files (x86)\\LibreOffice\\program\\soffice.exe",
        ]
        for p in win_paths:
            if os.path.exists(p):
                soffice = p
                break
    else:
        soffice = shutil.which("soffice")

    if not soffice:
        print("Error: 找不到 LibreOffice。请先安装：")
        print("  macOS: https://zh-cn.libreoffice.org/download/")
        print("  Windows: https://zh-cn.libreoffice.org/download/")
        print("  Linux: sudo apt install libreoffice")
        return None

    abs_docx = os.path.abspath(docx_path)
    out_dir = output_dir if output_dir else os.path.dirname(abs_docx) or "."
    os.makedirs(out_dir, exist_ok=True)

    cmd = [soffice, "--headless", "--convert-to", "pdf", "--outdir", out_dir, abs_docx]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

    if result.returncode != 0:
        print(f"Error: LibreOffice 转换失败: {result.stderr}")
        return None

    out_pdf = os.path.join(out_dir, Path(docx_path).stem + ".pdf")
    if not os.path.exists(out_pdf):
        print(f"Error: 转换后未找到 PDF: {out_pdf}")
        return None

    print(f"PDF 已生成: {out_pdf}")
    return out_pdf


def add_watermark(src_pdf, watermark_text, output_dir=None):
    """调用 watermark.py 添加水印"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    wm_script = os.path.join(script_dir, "watermark.py")

    if not os.path.exists(wm_script):
        print(f"Error: 找不到 watermark.py: {wm_script}")
        return False

    out_dir = output_dir if output_dir else os.path.dirname(os.path.abspath(src_pdf))
    os.makedirs(out_dir, exist_ok=True)

    stem = Path(src_pdf).stem
    out_pdf = os.path.join(out_dir, f"{stem}.pdf")

    cmd = [sys.executable, wm_script, src_pdf, out_pdf]
    if watermark_text:
        cmd.extend(["--watermark", watermark_text])

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    print(result.stdout.strip())
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        return False
    return True


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    action = sys.argv[1]

    if action == "build":
        docx_file = sys.argv[2]
        out_dir = sys.argv[3] if len(sys.argv) > 3 else None
        result = docx_to_pdf(docx_file, out_dir)
        sys.exit(0 if result else 1)

    elif action == "watermark":
        if len(sys.argv) < 4:
            print("用法: python3 pipeline.py watermark <源PDF> <水印文字> [输出目录]")
            sys.exit(1)
        src = sys.argv[2]
        text = sys.argv[3]
        out_dir = sys.argv[4] if len(sys.argv) > 4 else None
        ok = add_watermark(src, text, out_dir)
        sys.exit(0 if ok else 1)

    elif action == "all":
        if len(sys.argv) < 4:
            print("用法: python3 pipeline.py all <输入.docx> <水印文字> [输出目录]")
            sys.exit(1)
        docx_file = sys.argv[2]
        text = sys.argv[3]
        out_dir = sys.argv[4] if len(sys.argv) > 4 else None

        print("=== Step 1: DOCX → PDF ===")
        tmp = tempfile.gettempdir()
        pdf_result = docx_to_pdf(docx_file, tmp)
        if not pdf_result:
            sys.exit(1)

        tmp_pdf = os.path.join(tmp, Path(docx_file).stem + ".pdf")
        if not os.path.exists(tmp_pdf):
            print("Error: 未找到转换后的 PDF")
            sys.exit(1)

        print("\n=== Step 2: 加水印 ===")
        try:
            ok = add_watermark(tmp_pdf, text, out_dir)
        finally:
            if os.path.exists(tmp_pdf):
                os.remove(tmp_pdf)

        if not ok:
            sys.exit(1)

        print("\n✅ 全流程完成！")

    else:
        print(f"未知操作: {action}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
