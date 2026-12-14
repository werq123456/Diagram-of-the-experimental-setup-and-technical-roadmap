# Experimental Setup & Technical Roadmap Diagrams (`experimental-setup-and-research-workflow`)

[View the synthetic SVG](examples/setup.svg) · [Inspect its inputs](examples/setup.json) · [Source mapping](references/roadmap-ledger.md#optional-table-binding-and-export)

```bash
python scripts/roadmap.py examples/setup.json preview.svg --report preview.json --export --dpi 300
```

The example reads the adjacent synthetic source tables. Keep them together. Check source_checks.cells for row provenance and export for PDF/PNG verification. Re-run after changing an input. A conflicting link must be resolved against its source.


A pure-vector, source-grounded Skill for authoring, reconstructing, composing, and surgically editing scientific experimental setup (apparatus) diagrams, process flowcharts, multi-stage technical roadmaps, and linked quantitative data panels.

## Key Capabilities

1. **Fast Evidence Intake (`scripts/source_intake.py`)**: Hashes all `/input` files (SHA-256), writes concise `intake_summary.md` + `intake_report.json`, extracts page-indexed PDF text with figure/table caption detection, renders targeted PDF pages (`render-page`) or high-DPI panel crops (`crop`), summarizes CSV/TSV/XLSX sheets, and inventories supplied SVGs and renderers.
2. **Dual-Track Pure-Vector Apparatus & Roadmap Drawing (`scripts/roadmap.py` + `references/apparatus_svg_patterns.md`)**:
   - `roadmap.py` renders `apparatus` and `workflow` ledgers with explicit ports (`in`/`out`/`both`), 7 redundant flow encodings (`material`, `power`, `signal`, `assembly`, `sequence`, `dependency`, `uncertain`), explicit junction dots vs. short vector gap crossovers, and `route_contacts` / `overlapping_route_pairs` diagnostics.
   - `references/apparatus_svg_patterns.md` provides zero-`<filter>` pure-vector SVG patterns for complex reactors, valves, zoom insets, crossover bridge hops, and multi-stage chevron roadmaps.
3. **Source-Preserving Surgical SVG Edits, Multi-Panel Composition & Export (`scripts/artifact.py`)**: `inspect`, `edit-text`, `edit-attr`, `edit-batch` (canonical XML `c14n` revert proof), collision-safe `<g transform>` `compose`, and `inkscape -> rsvg-convert -> cairosvg -> pymupdf` 1-page PDF + RGB PNG `render`.
4. **Source-Table Charts & Contract Packaging (`scripts/chart.py`, `scripts/build_result.py`)**: Editable Matplotlib SVG charts (`svg.fonttype='none'`, Okabe-Ito palette, row-level `svg_id`) and dynamic `/app/output/result.json` verification.

## Dependencies & Self-Test

```bash
pip install -r requirements.txt
python scripts/self_test.py
```
