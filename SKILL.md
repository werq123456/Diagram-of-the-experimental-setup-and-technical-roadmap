---
name: experimental-setup-and-research-workflow
description: Create, reconstruct, compose, or surgically edit source-grounded scientific experimental setup (apparatus) diagrams, process flowcharts, and multi-stage technical roadmaps plus linked quantitative data panels. Combines fast evidence intake, publication-grade pure-vector native SVG authoring, a port-and-crossover-aware roadmap/apparatus engine, source-preserving SVG surgical edits, editable source-table charting, and verified vector PDF/PNG exports.
---

# Experimental Setup & Technical Roadmap Diagrams (`experimental-setup-and-research-workflow`)

Convert real experimental descriptions, equipment lists, method papers, and data tables into **100% pure-vector, natively editable, source-traceable** apparatus diagrams, process flowcharts, and technical roadmaps with verified PDF and PNG exports.

## 0. Setup & Non-Negotiable Ground-Truth Rules

```bash
export SKILL_DIR="${SKILL_DIR:-/skills/weekly-skill}"
[ -d "$SKILL_DIR/scripts" ] || export SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
mkdir -p /app/work /app/output
```

### Hard Rules
1. **Primary Files Are Ground Truth**: Read `/input/case.json`, `task.md`, actual PDF pages/figures/captions, CSV/TSV/XLSX tables, and any supplied `.svg`. Never invent missing equipment parts, operating parameters, port connections, or step numbers from noisy labels; mark unsupported details explicitly as uncertain.
2. **Apparatus Fidelity**: Inventory distinct components, counts, exact names, ports, and physical containment. Record connections as `source component/port -> destination component/port` with supported direction and medium (`material`, `power`, `signal`, `assembly`). Keep **true physical junctions** (dot) strictly distinct from **non-connecting line crossovers** (short vector gap/bridge hop), and label actual feed, outlet, recycle, and waste endpoints.
3. **Technology Roadmap & Process Fidelity**: Preserve exact source step numbers (`Step 1`, `Stage II`, etc.). Separate sequential order (`sequence`) from prerequisite dependencies (`dependency`), align parallel branches, label decision gate outcomes (`Pass` / `Fail` / criteria), and route feedback/retest loops cleanly around the perimeter.
4. **Pure-Vector Editable Output (Zero `<filter>` & Zero `...` Truncation)**: Keep every label as editable `<text>`, never use `<filter>` / `<feDropShadow>` (breaks across `rsvg-convert`/CairoSVG/PyMuPDF), never truncate component/parameter/unit names with `...`, and ensure the legend matches every stroke color, dash pattern, arrow, and junction dot on the canvas.
5. **Early-Save & Visual Verification**: Save editable `.svg`, verified 1-page `.pdf`, 300-DPI `.png`, evidence ledger, and `/app/output/result.json` early, then visually inspect the rendered PNG and verify every component, port, arrow direction, and step number bidirectionally against the primary source.

---

## 1. Execution Workflow

### Step 1 — Fast Evidence & Asset Intake (One Command)

```bash
python3 "$SKILL_DIR/scripts/source_intake.py" inspect \
  --input-dir /input --work-dir /app/work
```

Immediately read `/app/work/intake_summary.md` and `/app/work/pdf_text/*.txt`:
- Record `case_id`, `output_contract`, required panels (apparatus, workflow/roadmap, chart, or SVG edit), filenames, canvas constraints, and SHA-256 hashes.
- Render ONLY the specific PDF page(s) containing target figures or apparatus schematics:
```bash
python3 "$SKILL_DIR/scripts/source_intake.py" render-page \
  /input/paper.pdf /app/work/page_setup.png --page 4 --dpi 180
python3 "$SKILL_DIR/scripts/source_intake.py" crop \
  /input/paper.pdf /app/work/crop_setup.png --page 4 --rect 50 80 545 460 --dpi 260
```

---

### Step 2 — Choose the Best Authoring Route Per Panel

#### Route A1 — Port & Crossover-Aware Apparatus / Roadmap Engine (`scripts/roadmap.py`)
Ideal for clean port-connected experimental setups (`mode: "apparatus"`) and multi-stage numbered technical roadmaps (`mode: "workflow"`). Automatically distinguishes source-defined junctions (solid dot) from non-connecting line crossovers (short vector gap), checks `route_contacts` and `overlapping_route_pairs`, and generates an evidence-linked layered SVG + JSON ledger. See `$SKILL_DIR/references/roadmap-ledger.md` and `$SKILL_DIR/examples/setup.json`:

```bash
python3 "$SKILL_DIR/scripts/roadmap.py" \
  /app/work/ledger.json /app/output/figure.svg \
  --report /app/output/evidence_ledger.json
```

Inspect `route_contacts` and `overlapping_route_pairs` in `/app/output/evidence_ledger.json` and resolve touching or collinear routes with explicit `via` waypoints before export.

#### Route A2 — Rich Native Pure-Vector SVG (When Physical Geometry or Special Panels Exceed `roadmap.py`)
When an apparatus figure needs custom physical silhouettes (reaction vessels, distillation/chromatography columns, peristaltic/syringe pumps, optical benches, zoomed detail insets, or rich multi-stage chevron roadmaps), **write a clean Python script that directly outputs layered pure-vector native SVG** and a companion JSON evidence ledger:
- Use pure-vector motifs from `$SKILL_DIR/references/apparatus_svg_patterns.md` (zero `<filter>` / `<feDropShadow>`, editable `<text>`, Inkscape named layers `layer-frames`, `layer-connections`, `layer-components`, `layer-labels`, `layer-legend`, stable IDs `component-...` / `connection-...` with `data-evidence="..."`).

#### Route B — Source-Preserving Surgical SVG Edit (`scripts/artifact.py`)
When asked to edit an existing `.svg`, inspect it first and apply verified surgical edits (`edit-text`, `edit-attr`, or `edit-batch` — every edit reverts and verifies canonical XML `c14n` identity, proving `other_xml_changes: false`). See `$SKILL_DIR/references/source-and-export.md`:

```bash
python3 "$SKILL_DIR/scripts/artifact.py" inspect /input/original.svg \
  --report /app/work/svg_inventory.json

python3 "$SKILL_DIR/scripts/artifact.py" edit-text \
  /input/original.svg /app/output/edited.svg \
  --id target-id --before "Original label" --after "Updated label" \
  --report /app/output/edit_report.json
```

#### Route C — Source-Table Quantitative Charts (`scripts/chart.py` OR Dedicated Matplotlib)
Plot directly from supplied CSV/TSV/XLSX rows with exact units and interval bounds:
```bash
python3 "$SKILL_DIR/scripts/chart.py" \
  /input/data.csv /app/output/panel_b.svg \
  --report /app/output/chart_report.json \
  --kind line --x time --x-type number --y response --series group \
  --lower lower --upper upper \
  --title "Measured Response" --xlabel "Time (min)" --ylabel "Response (unit)"
```
*(For specialized plots outside `chart.py`, write a dedicated Matplotlib script with `svg.fonttype = 'none'` and `pdf.fonttype = 42` so every label remains natively editable.)*

#### Route D — Multi-Panel Composition (`scripts/artifact.py compose`)
Combine apparatus/roadmap and chart SVGs into one layered editable multi-panel vector SVG (`A`, `B`, ...) with collision-safe ID prefixing:
```bash
python3 "$SKILL_DIR/scripts/artifact.py" compose \
  --panel A=/app/work/panel_a.svg --panel B=/app/work/panel_b.svg \
  --cols 2 --out /app/output/figure.svg --report /app/output/compose_report.json
```

---

### Step 3 — Render Verified Vector PDF/PNG & Bidirectional Audit

```bash
python3 "$SKILL_DIR/scripts/artifact.py" render \
  /app/output/figure.svg /app/output/figure \
  --dpi 300 --expect-text "KeyComponent" --report /app/output/render_report.json
```
Visually inspect `/app/output/figure.png`: verify every component, count, port connection, arrow direction, junction vs. crossover gap, step number, unit, and legend item bidirectionally against the source. Fix any clipped label or ambiguous crossing in the source SVG and re-render.

---

### Step 4 — Assemble & Verify `/app/output/result.json`

```bash
python3 "$SKILL_DIR/scripts/build_result.py" \
  --case-json /input/case.json \
  --status completed \
  --summary "Concise factual summary of apparatus/roadmap figure, source-linked components and flows, editable SVG, and verified PDF/PNG exports." \
  --svg /app/output/figure.svg \
  --diagram-report /app/output/evidence_ledger.json \
  --render-report /app/output/render_report.json \
  --chart-report /app/output/chart_report.json \
  --edit-report /app/output/edit_report.json \
  --intake-json /app/work/intake_report.json \
  --out /app/output/result.json
```

*(Omit optional flags not used in this case.)* If `/input/case.json` defines custom `output_contract` fields, write them to `/app/work/extra_fields.json` and pass `--extra-fields /app/work/extra_fields.json`. Report missing source specs, ambiguous ports, or unavailable renderers honestly in `--uncertainty` (and `--status partial` when incomplete).
