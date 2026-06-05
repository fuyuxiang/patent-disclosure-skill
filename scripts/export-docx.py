#!/usr/bin/env python3
"""
Convert patent disclosure Markdown to formatted Word document.

Usage:
  python3 export-docx.py <input.md> [output.docx]

Requires: pip install python-docx
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt, Cm, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
except ImportError:
    print("ERROR: python-docx not installed. Run: pip install python-docx")
    sys.exit(1)


def parse_markdown_sections(md_text: str) -> list:
    """Parse markdown into sections with title and content."""
    sections = []
    current_title = ""
    current_content = []

    for line in md_text.split("\n"):
        # Match Chinese numeral headers: 一、二、三...
        header_match = re.match(r"^(#{1,3})\s+(.+)$", line)
        cn_header_match = re.match(r"^([一二三四五六七八九十]+)、(.+)$", line)

        if header_match or cn_header_match:
            if current_title or current_content:
                sections.append({"title": current_title, "content": "\n".join(current_content)})
            if header_match:
                current_title = header_match.group(2)
            else:
                current_title = f"{cn_header_match.group(1)}、{cn_header_match.group(2)}"
            current_content = []
        else:
            current_content.append(line)

    if current_title or current_content:
        sections.append({"title": current_title, "content": "\n".join(current_content)})

    return sections


def create_docx(sections: list, output_path: str, diagrams_dir: str = "") -> None:
    """Create formatted Word document from parsed sections."""
    doc = Document()

    # Page setup: A4, margins 2.5cm top/bottom, 3cm left/right
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3)
    section.right_margin = Cm(3)

    for sec in sections:
        if sec["title"]:
            heading = doc.add_heading(sec["title"], level=1)
            for run in heading.runs:
                run.font.name = "黑体"
                run.font.size = Pt(16)

        content = sec["content"].strip()
        if not content:
            continue

        for para_text in content.split("\n\n"):
            para_text = para_text.strip()
            if not para_text:
                continue

            # Handle image references: ![alt](path)
            img_match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", para_text)
            if img_match:
                img_path = img_match.group(2)
                if diagrams_dir and not os.path.isabs(img_path):
                    img_path = os.path.join(diagrams_dir, img_path)
                if os.path.exists(img_path):
                    doc.add_picture(img_path, width=Inches(5))
                    caption = doc.add_paragraph(img_match.group(1))
                    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                continue

            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.line_spacing = 1.5
            paragraph.paragraph_format.first_line_indent = Cm(0.74)  # 2 chars
            run = paragraph.add_run(para_text)
            run.font.name = "宋体"
            run.font.size = Pt(12)  # 小四

    doc.save(output_path)
    print(f"Exported: {output_path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: export-docx.py <input.md> [output.docx]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else input_path.replace(".md", ".docx")

    with open(input_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    diagrams_dir = str(Path(input_path).parent / "diagrams")
    sections = parse_markdown_sections(md_text)
    create_docx(sections, output_path, diagrams_dir)


if __name__ == "__main__":
    main()
