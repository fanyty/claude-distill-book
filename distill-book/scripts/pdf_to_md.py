#!/usr/bin/env python3
"""
PDF 转 Markdown 脚本
使用 pdfplumber 提取文本和表格
"""

import sys
import os
import pdfplumber
from pathlib import Path


def pdf_to_markdown(pdf_path, output_dir):
    """将 PDF 转换为 Markdown"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"共 {total_pages} 页")

        markdown_content = []

        for i, page in enumerate(pdf.pages, 1):
            print(f"处理第 {i}/{total_pages} 页...")

            # 提取文本
            text = page.extract_text()
            if text:
                markdown_content.append(f"\n\n---\n\n## 第 {i} 页\n\n")
                markdown_content.append(text)

            # 提取表格
            tables = page.extract_tables()
            for table_idx, table in enumerate(tables, 1):
                markdown_content.append(f"\n\n### 表格 {table_idx}\n\n")
                # 转换为 Markdown 表格
                if table:
                    headers = table[0]
                    markdown_content.append("| " + " | ".join(str(h) if h else "" for h in headers) + " |\n")
                    markdown_content.append("| " + " | ".join("---" for _ in headers) + " |\n")
                    for row in table[1:]:
                        markdown_content.append("| " + " | ".join(str(cell) if cell else "" for cell in row) + " |\n")

        # 写入主文件
        main_output = output_dir / "book.md"
        with open(main_output, "w", encoding="utf-8") as f:
            f.write("".join(markdown_content))

        print(f"完成！输出目录: {output_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python pdf_to_md.py <pdf_path> <output_dir>")
        sys.exit(1)

    pdf_to_markdown(sys.argv[1], sys.argv[2])
