---
name: experimental-setup-and-research-workflow
description: Create, reconstruct, compose, or surgically edit source-grounded scientific experimental setup (apparatus) diagrams, process flowcharts, and multi-stage technical roadmaps plus linked quantitative data panels. Combines fast evidence intake, publication-grade pure-vector native SVG authoring, a port-and-crossover-aware roadmap/apparatus engine, source-preserving SVG surgical edits, editable source-table charting, and verified vector PDF/PNG exports.
---

# Experimental Setup & Technical Roadmap Diagrams (`experimental-setup-and-research-workflow`)

Read the actual case, source documents and starting artwork. Identify the required panels, protected objects, source version, dimensions, language and file contract. Use the first applicable route below. Save the editable figure early.

```bash
S=/skills/weekly-skill/scripts
W=/app/work
O=/app/output
mkdir -p "$W" "$O"
python3 "$S/source_intake.py" inspect --input-dir /input --work-dir "$W"
```

Check /input/case.json and task.md. Read each relevant source page, caption and legend, including cropped details. For example use source_intake.py render-page /input/paper.pdf "$W/page.png" --page 4 --dpi 180 with the actual page. Map every object, connection and claim to a file and locator. Keep uncertain elements visible and explain conflicting evidence. Follow the actual subject of each panel.

## Existing figure edits

Inspect the supplied source and change only what the work order identifies. Preserve the original and retain IDs, transforms, untouched geometry and styles. Check the visual and XML differences. Use the real fields in the [edit and export recipes](references/source-and-export.md).

```bash
python3 "$S/artifact.py" inspect /input/original.svg --report "$W/inventory.json"
python3 "$S/artifact.py" edit-text /input/original.svg "$O/figure.svg" --id target-id --before "Original" --after "Updated" --report "$O/edits.json"
```

## Spatial apparatus or technical route

For physical apparatus, sketch the actual arrangement first. Identify containment, quantity, orientation, sensing point and correct port on each device. Preserve height or clearances when meaningful. Separate material, electrical, control and signal paths with labeled line styles. Follow each path in both the figure and source. Check arrow tips and distinguish crossovers from junctions. For spatially important geometry, construct native layered SVG using [equipment patterns](references/apparatus_svg_patterns.md). Keep native text, meaningful groups and a separate ID-to-source ledger.

For a schematic or workflow, use [ledger fields](references/roadmap-ledger.md) and the [synthetic example](examples/setup.json). Build a fresh spec from the actual inputs. Use mode apparatus for port connections and workflow for dependencies. In workflows connect input, operation, intermediate output and decision in reading order. Label each branch with its condition. Check failure and rework paths separately. Trace loops back to their exact return step. Supply via points for congested routes and label_at for close branches.

```bash
python3 "$S/roadmap.py" "$W/spec.json" "$O/figure.svg" --report "$O/ledger.json"
```

## Quantitative or mixed panels

Plot from actual table rows. Check group order, units, scale, sample size and interval semantics. Preserve explicit endpoints and record any transformation. Use an appropriate native vector chart for specialized encodings. Compare representative marks with the source before composition.

```bash
python3 "$S/chart.py" /input/data.csv "$W/b.svg" --report "$O/rows.json" --kind line --x time --x-type number --y response --series group --title "Response" --xlabel "Time (min)" --ylabel "Response (mV)"
python3 "$S/artifact.py" compose --panel A="$W/a.svg" --panel B="$W/b.svg" --cols 2 --out "$O/figure.svg" --report "$O/composition.json"
```

## Deliver

```bash
python3 "$S/artifact.py" render "$O/figure.svg" "$O/figure" --dpi 300 --report "$O/render.json"
python3 "$S/build_result.py" --case-json /input/case.json --svg "$O/figure.svg" --diagram-report "$O/ledger.json" --render-report "$O/render.json" --out "$O/result.json"
```

Adapt the filenames and include only existing reports. Use --edit-report or --chart-report where appropriate. Supply extra contract fields via --extra-fields and a JSON file. Check the rendered PNG at intended size against the PDF and source. Verify labels, legend, ports, crossing gaps, panel order and line continuity. Repair the source and render again after edits. Reopen result.json and check exact case_id, output_contract types, paths, changes, source locations and limitations. Use partial status when needed.
