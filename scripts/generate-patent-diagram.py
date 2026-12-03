#!/usr/bin/env python3
"""
Patent diagram SVG generator.

Usage:
  python3 generate-patent-diagram.py <type> <output-path> <data-json>

Types: architecture, flowchart, data-flow
Data JSON format:
  architecture and data-flow: {"title": "...", "nodes": [{"id": "101", "label": "..."}], "edges": [{"from": "101", "to": "102", "label": "..."}]}
  flowchart: {"title": "...", "steps": [{"id": "S101", "label": "...", "type": "process|decision|start|end"}], "edges": [{"from": "S101", "to": "S102", "label": "..."}]}
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Dict, List
from xml.sax.saxutils import escape

STYLE = {
    "background": "#ffffff",
    "stroke": "#000000",
    "stroke_width": 1.5,
    "stroke_thin": 1.0,
    "leader_width": 0.5,
    "font_family": "SimSun, 'Songti SC', serif",
    "font_label": 12,
    "font_inner": 10,
    "node_width": 140,
    "node_height": 50,
    "h_gap": 60,
    "v_gap": 80,
    "viewbox_w": 960,
    "viewbox_h": 640,
}


@dataclass
class Node:
    id: str
    label: str
    x: float = 0
    y: float = 0
    width: float = STYLE["node_width"]
    height: float = STYLE["node_height"]
    shape: str = "rect"  # rect, diamond, rounded


@dataclass
class Edge:
    from_id: str
    to_id: str
    label: str = ""


def layout_architecture(nodes: List[Node]) -> None:
    """Simple grid layout for architecture diagrams."""
    cols = min(4, len(nodes))
    for i, node in enumerate(nodes):
        col = i % cols
        row = i // cols
        node.x = 80 + col * (STYLE["node_width"] + STYLE["h_gap"])
        node.y = 100 + row * (STYLE["node_height"] + STYLE["v_gap"])


def layout_flowchart(nodes: List[Node]) -> None:
    """Top-to-bottom sequential layout for flowcharts."""
    for i, node in enumerate(nodes):
        node.x = (STYLE["viewbox_w"] - STYLE["node_width"]) / 2
        node.y = 60 + i * (STYLE["node_height"] + STYLE["v_gap"])
        if node.shape == "diamond":
            node.width = STYLE["node_width"] * 1.2
            node.height = STYLE["node_height"] * 1.2


def render_node_svg(node: Node) -> str:
    """Render a single node as SVG element."""
    parts = []
    cx = node.x + node.width / 2
    cy = node.y + node.height / 2

    if node.shape == "diamond":
        points = (
            f"{cx},{node.y} "
            f"{node.x + node.width},{cy} "
            f"{cx},{node.y + node.height} "
            f"{node.x},{cy}"
        )
        parts.append(
            f'<polygon points="{points}" '
            f'fill="none" stroke="{STYLE["stroke"]}" '
            f'stroke-width="{STYLE["stroke_width"]}"/>'
        )
    elif node.shape == "rounded":
        parts.append(
            f'<rect x="{node.x}" y="{node.y}" '
            f'width="{node.width}" height="{node.height}" '
            f'rx="20" ry="20" '
            f'fill="none" stroke="{STYLE["stroke"]}" '
            f'stroke-width="{STYLE["stroke_width"]}"/>'
        )
    else:
        parts.append(
            f'<rect x="{node.x}" y="{node.y}" '
            f'width="{node.width}" height="{node.height}" '
            f'fill="none" stroke="{STYLE["stroke"]}" '
            f'stroke-width="{STYLE["stroke_width"]}"/>'
        )

    # label
    parts.append(
        f'<text x="{cx}" y="{cy + 4}" '
        f'text-anchor="middle" '
        f'font-family="{STYLE["font_family"]}" '
        f'font-size="{STYLE["font_inner"]}" '
        f'fill="{STYLE["stroke"]}">{escape(node.label)}</text>'
    )

    # reference mark
    parts.append(
        f'<text x="{node.x + node.width + 5}" y="{node.y + 12}" '
        f'font-family="{STYLE["font_family"]}" '
        f'font-size="{STYLE["font_label"]}" '
        f'fill="{STYLE["stroke"]}">{escape(node.id)}</text>'
    )

    return "\n".join(parts)


def render_edge_svg(edge: Edge, nodes_map: Dict[str, Node]) -> str:
    """Render edge as arrow between two nodes."""
    src = nodes_map[edge.from_id]
    dst = nodes_map[edge.to_id]
    x1 = src.x + src.width / 2
    y1 = src.y + src.height
    x2 = dst.x + dst.width / 2
    y2 = dst.y

    parts = [
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{STYLE["stroke"]}" '
        f'stroke-width="{STYLE["stroke_width"]}" '
        f'marker-end="url(#arrowhead)"/>'
    ]

    if edge.label:
        mx = (x1 + x2) / 2 + 5
        my = (y1 + y2) / 2
        parts.append(
            f'<text x="{mx}" y="{my}" '
            f'font-family="{STYLE["font_family"]}" '
            f'font-size="{STYLE["font_inner"] - 1}" '
            f'fill="{STYLE["stroke"]}">{escape(edge.label)}</text>'
        )

    return "\n".join(parts)


def render_svg(diagram_type: str, data: dict) -> str:
    """Main render function."""
    nodes: List[Node] = []
    if diagram_type in ("architecture", "data-flow"):
        for n in data.get("nodes", []):
            nodes.append(Node(id=n["id"], label=n["label"]))
        layout_architecture(nodes)
    elif diagram_type == "flowchart":
        for s in data.get("steps", []):
            shape = "rect"
            if s.get("type") == "decision":
                shape = "diamond"
            elif s.get("type") in ("start", "end"):
                shape = "rounded"
            nodes.append(Node(id=s["id"], label=s["label"], shape=shape))
        layout_flowchart(nodes)
    else:
        raise ValueError(f"Unknown diagram type: {diagram_type}")

    edges = [
        Edge(from_id=edge["from"], to_id=edge["to"], label=edge.get("label", ""))
        for edge in data.get("edges", [])
    ]

    # adjust viewbox height
    max_y = max((n.y + n.height for n in nodes), default=400) + 80
    vb_h = max(STYLE["viewbox_h"], int(max_y))

    nodes_map = {n.id: n for n in nodes}
    if len(nodes_map) != len(nodes):
        raise ValueError("Diagram contains duplicate node IDs")

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {STYLE["viewbox_w"]} {vb_h}" '
        f'width="{STYLE["viewbox_w"]}" height="{vb_h}">',
        '<defs>',
        '  <marker id="arrowhead" markerWidth="10" markerHeight="7" '
        'refX="10" refY="3.5" orient="auto">',
        f'    <polygon points="0 0, 10 3.5, 0 7" fill="{STYLE["stroke"]}"/>',
        '  </marker>',
        '</defs>',
        f'<rect width="100%" height="100%" fill="{STYLE["background"]}"/>',
    ]

    # title
    title = data.get("title", "")
    if title:
        svg_parts.append(
            f'<text x="{STYLE["viewbox_w"] / 2}" y="40" '
            f'text-anchor="middle" '
            f'font-family="{STYLE["font_family"]}" '
            f'font-size="16" font-weight="bold" '
            f'fill="{STYLE["stroke"]}">{escape(title)}</text>'
        )

    # edges first (behind nodes)
    for edge in edges:
        if edge.from_id not in nodes_map or edge.to_id not in nodes_map:
            raise ValueError(f"Edge references an unknown node: {edge.from_id} -> {edge.to_id}")
        svg_parts.append(render_edge_svg(edge, nodes_map))

    # nodes
    for node in nodes:
        svg_parts.append(render_node_svg(node))

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


def main():
    if len(sys.argv) < 3:
        print("Usage: generate-patent-diagram.py <type> <output> [data-json]")
        print("Types: architecture, flowchart, data-flow")
        sys.exit(1)

    diagram_type = sys.argv[1]
    output_path = sys.argv[2]
    data_json = sys.argv[3] if len(sys.argv) > 3 else "{}"

    try:
        data = json.loads(data_json)
        if not isinstance(data, dict):
            raise ValueError("Diagram data must be a JSON object")
        svg_content = render_svg(diagram_type, data)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        sys.exit(f"ERROR: {exc}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(svg_content)

    print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()
