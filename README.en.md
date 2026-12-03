<p align="center">
  <h1 align="center">📄 Patent Disclosure Skill</h1>
  <p align="center">
    <strong>AI-Powered Patent Disclosure Document Generator · Skill</strong>
  </p>
  <p align="center">
    <a href="./README.md">中文</a> | English
  </p>
</p>

---

Generate complete patent disclosure documents compliant with the China National Intellectual Property Administration (CNIPA) standards through adaptive multi-turn dialogue.

## Features

- **Adaptive Multi-Turn Dialogue** — Automatically adjusts conversation depth and strategy based on user role (inventor/patent agent) and input type (verbal description/documents/code repository)
- **Three Technical Domains** — Built-in terminology and professional phrasing for computer software, mechanical engineering, and electronics/communications
- **Patent Language Normalization** — Applies standard patent expressions, filters AI-generated boilerplate, produces output that reads like it was written by a senior patent agent
- **Automated SVG Diagrams** — Generates system architecture diagrams, method flowcharts, and data flow diagrams in strict compliance with patent drawing requirements (pure black-and-white, three-digit reference numerals, leader line standards)
- **Word Export** — One-click export to A4-formatted `.docx` (SimSun font, 12pt, 1.5x line spacing)
- **Section-by-Section Confirmation** — Core sections are generated and confirmed individually to minimize rework

## Quick Start

### Prerequisites

- Any AI coding tool that supports loading Skills (e.g., Claude Code, Cursor, Windsurf, Cline, etc.)
- Python 3.8+ (for diagram generation and Word export)
- Install `python3 -m pip install python-docx` for Word export. Word export with SVG drawings also requires `rsvg-convert` (librsvg) on PATH.

### Installation

Clone this repository:

```bash
git clone https://github.com/fuyuxiang/patent-disclosure-skill.git
```

Import `SKILL.md` as a skill in your AI tool. The exact method depends on your tool:

- **Claude Code** — Reference the skill file in your project
- **Cursor / Windsurf** — Import as custom prompt or rules
- **Cline / Aider** — Load as system prompt or project context
- **Other tools** — Any tool that supports loading custom instructions/prompt files

### Usage

Trigger in any AI tool that supports skills:

```
> Help me write a patent disclosure document
```

Or describe your invention directly:

```
> I invented a knowledge-graph-based intelligent Q&A method, need to write a patent
```

The skill activates automatically and guides you through the entire process.

> 💡 This skill is tool-agnostic. It works with any AI coding assistant that can load custom prompts/skills.

## Workflow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Phase 1    │────▶│  Phase 2    │────▶│  Phase 3    │
│  Icebreaker │     │  Core Info  │     │  Outline    │
│  & Assess   │     │  Collection │     │  Confirm    │
└─────────────┘     └─────────────┘     └─────────────┘
                                               │
       ┌───────────────────────────────────────┘
       ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Phase 4    │────▶│  Phase 5    │────▶│  Phase 6    │
│  Section    │     │  Diagram    │     │  Assembly   │
│  Generation │     │  Generation │     │  & Output   │
└─────────────┘     └─────────────┘     └─────────────┘
```

| Phase | Turns | Description |
|-------|-------|-------------|
| Icebreaker & Assess | 1-2 | Determine user role, input type, technical domain |
| Core Info Collection | 5-15 | Adaptive depth, one question per turn |
| Outline Confirmation | 1 | Present document structure for user approval |
| Section Generation | 4-6 | Core sections confirmed individually; auxiliary sections batched |
| Diagram Generation | Auto | Extract structure from technical solution, generate SVG |
| Assembly & Output | 1 | Output Markdown + optional Word export |

## Project Structure

```
patent-disclosure-skill/
├── SKILL.md                          # Skill definition (workflow + dialogue strategy)
├── references/
│   ├── patent-style-guide.md         # Patent writing style guide
│   ├── patent-diagram-style.md       # Diagram format specification
│   ├── computer-software.md          # CS/Software domain terms and phrasing
│   ├── electronics.md                # Electronics/Comms domain terms and phrasing
│   └── mechanical.md                 # Mechanical domain terms and phrasing
├── scripts/
│   ├── generate-patent-diagram.py    # SVG diagram generator
│   ├── validate-svg.py               # SVG syntax validator
│   └── export-docx.py               # Markdown → Word exporter
└── templates/
    ├── architecture.svg              # System architecture template
    └── flowchart.svg                 # Method flowchart template
```

## Diagram Generation

Automatically extracts nodes and relationships from the technical solution to generate patent-compliant SVG diagrams:

```bash
python3 scripts/generate-patent-diagram.py architecture output.svg '{
  "title": "Fig.1 System Architecture Diagram",
  "nodes": [
    {"id": "101", "label": "Data Collection Module"},
    {"id": "102", "label": "Data Processing Module"},
    {"id": "103", "label": "Result Output Module"}
  ],
  "edges": [
    {"from": "101", "to": "102", "label": "raw data"},
    {"from": "102", "to": "103", "label": "processed result"}
  ]
}'
```

Diagram specifications:
- Pure black-and-white lines, no grayscale/color/shadows
- Three-digit reference numerals (101, 102, 103...)
- Review generated leader lines and adjust any that cross or pass through other components
- Supported types: `architecture`, `flowchart`, `data-flow`

Run `python3 scripts/validate-svg.py output.svg` to check the drawing. The validator tries rendering when `rsvg-convert` is available and checks XML syntax and the SVG root otherwise.

Reference drawings in standalone Markdown paragraphs, for example `![Fig. 1](diagrams/figure-1.svg)`. Run `python3 scripts/export-docx.py output/disclosure.md` to export to Word. Drawing paths are relative to the Markdown file, and SVG drawings are converted to PNG before embedding.

## Output Example

Generated disclosure document structure:

```markdown
1. Title of Invention
2. Technical Field
3. Background Art
4. Summary of Invention
    - Technical Problem
    - Technical Solution
    - Beneficial Effects
5. Description of Drawings
6. Detailed Description of Embodiments
```

Output locations:
- Document: `output/patent-disclosure-{title}.md`
- Diagrams: `output/diagrams/figure-*.svg`
- Word: `output/patent-disclosure-{title}.docx` (optional)

## Quality Assurance

Automated quality checks run after generation:

- ✅ Technical problems and beneficial effects correspond one-to-one
- ✅ Reference numerals consistent between text and diagrams
- ✅ No prohibited expressions (AI boilerplate filtered)
- ✅ Technical terminology consistent throughout
- ✅ Method steps are reproducible by a person skilled in the art
- ✅ No hollow summaries or evaluative paragraphs

## Customization

### Adding a New Domain

Create `references/{domain}.md` containing:

1. Domain definition
2. Terminology mapping (colloquial → standard)
3. Typical sentence patterns (system/method types)
4. Section emphasis notes

### Modifying Style Rules

Edit `references/patent-style-guide.md` to adjust:

- Standard expression templates
- Prohibited expression list
- Paragraph organization structure
- Writing style rules

## Use Cases

| Scenario | Turns | Description |
|----------|-------|-------------|
| Inventor + verbal description | 15-20 | Deep guidance, from idea to complete document |
| Inventor + existing documents | 8-12 | Extract key info from docs, confirm and supplement |
| Patent agent | 5-8 | Fast mode, accelerated drafting |
| Code repository conversion | Varies | Read code structure first, then confirm with user |

## License

Original project code is available under the [PolyForm Noncommercial License 1.0.0](LICENSE) for the purposes permitted by that license. Commercial uses outside those purposes require separate permission from the maintainers.

Third-party components retain their respective licenses. This update does not revoke rights already granted under earlier licenses.
