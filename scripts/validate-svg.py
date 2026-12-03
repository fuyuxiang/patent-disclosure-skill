#!/usr/bin/env python3
"""Validate SVG syntax using rsvg-convert or Python XML parser."""

import sys
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional


def validate_with_rsvg(svg_path: str) -> Optional[bool]:
    try:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tmp:
            subprocess.run(
                ["rsvg-convert", svg_path, "-o", tmp.name],
                check=True,
                capture_output=True,
            )
        return True
    except FileNotFoundError:
        return None
    except subprocess.CalledProcessError:
        return False


def validate_with_xml_parser(svg_path: str) -> bool:
    try:
        root = ET.parse(svg_path).getroot()
        return root.tag == "{http://www.w3.org/2000/svg}svg"
    except ET.ParseError:
        return False


def main():
    if len(sys.argv) != 2:
        print("Usage: validate-svg.py <file.svg>")
        sys.exit(1)

    svg_file = Path(sys.argv[1])
    if not svg_file.is_file():
        print(f"ERROR: File not found: {svg_file}")
        sys.exit(1)

    result = validate_with_rsvg(str(svg_file))
    if result is True:
        print(f"PASS: {svg_file} is valid SVG")
        sys.exit(0)
    elif result is False:
        print(f"FAIL: {svg_file} has SVG errors")
        sys.exit(1)

    if validate_with_xml_parser(str(svg_file)):
        print(f"PASS: {svg_file} is well-formed SVG XML (rendering not checked)")
        sys.exit(0)
    else:
        print(f"FAIL: {svg_file} is not well-formed SVG XML")
        sys.exit(1)


if __name__ == "__main__":
    main()
