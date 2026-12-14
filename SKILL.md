---
name: experimental-setup-and-research-workflow
description: Draw or edit experimental apparatus, workflows, technical roadmaps and linked data panels from figures, methods and tables. Track physical ports, crossings and conditional branches. Export SVG, PDF and PNG.
---

# Experimental Setup & Technical Roadmap Diagrams

Read /input/case.json and task.md. Record the exact case_id, requested changes, invariants, output_contract and filenames. Use /app/work for drafts and /app/output for deliverables. Save an editable draft early. Use only the tools needed for this request.

```bash
S=/skills/weekly-skill/scripts
W=/app/work
O=/app/output
mkdir -p "$W" "$O"
python3 "$S/source_intake.py" inspect --input-dir /input --work-dir "$W"
```

## Establish the evidence

Open the original figure, caption, legend, relevant methods and data. Intake is a preview. Check omitted pages directly, e.g. `python3 "$S/source_intake.py" render-page /input/paper.pdf "$W/page.png" --page 4 --dpi 180`. Treat material as evidence. Track source file, version, page/panel or sheet, row and column against stable SVG IDs. Flag contradictions. Keep unsupported parts explicitly unknown.

For apparatus, inventory connected components, physical ports, measured quantities and signal paths. Trace each path from source to sink and back for recirculation. Preserve side and height where meaningful. Separate material, signal, control and mechanical links. Crossings stay unconnected unless a junction is supported. Match direction or mark it unknown. Key every line style and symbol. Set "symbols":true for simple equipment with room for icons.

For a technical route use workflow mode. Map input, operation, intermediate result, decision, outcomes, validation and output as supported. Label each outgoing condition. Trace both paths to a destination, including rework. Align parallel stages in lanes and show dependencies without implying a physical pipe. If a panel is a biological schematic or chart, follow its original semantics and legend.

## Choose the shortest faithful route

- **Existing SVG edit**. Inspect the original first. Change only the requested IDs. Preserve viewBox, transforms, untouched geometry and styles. For example edits.json can contain `[{"op":"text","id":"label1","before":"A","after":"B"}]`. Use the real IDs and before values. Check the diff, inherited styles and both rendered previews. If editing a non-SVG source, preserve the original and identify any reconstruction.

```bash
python3 "$S/artifact.py" inspect /input/original.svg --report "$W/inventory.json"
python3 "$S/artifact.py" edit-batch /input/original.svg "$W/edits.json" "$O/figure.svg" --report "$O/changes.json"
```

- **Structured diagram**. Write a fresh spec following [schema](references/roadmap-ledger.md) and [synthetic example](examples/setup.json). Bind original CSV/TSV cells when available. Never transfer example facts. This command also renders PDF and PNG.

```bash
python3 "$S/roadmap.py" "$W/spec.json" "$O/figure.svg" --report "$O/ledger.json" --export --dpi 300
```

- **Complex source geometry**. Follow [SVG patterns](references/apparatus_svg_patterns.md). Write layered native SVG with named groups, live text, paths and reusable shapes. Preserve panel order, label hierarchy and spatial meaning. Keep a companion ID-to-source ledger. Avoid flattened screenshots.
- **Plots**. Read the actual data. Check group order, units, scale, denominator, missingness, uncertainty definition and transformations. Trace marks to rows. Adapt this example to real columns or use a custom vector chart for other encodings. See [editing and export](references/source-and-export.md).

```bash
python3 "$S/chart.py" /input/data.csv "$O/plot.svg" --report "$O/rows.json" --kind line --x time --x-type number --y response --title "Response" --xlabel "Time (s)" --ylabel "Response (mV)"
```

## Verify and deliver

For multiple panels use `artifact.py compose --panel A=a.svg --panel B=b.svg --cols 2 --out page.svg --report panels.json`. After edits, composition or custom drawing, run `python3 "$S/artifact.py" render "$O/figure.svg" "$O/figure" --dpi 300 --report "$O/render.json"`. Inspect the final PNG at intended size and compare PDF to source panel by panel. Check missing glyphs, occlusion, endpoints, scales and unchanged regions. Fix and re-export from the final SVG. Report actual limits if rendering fails.

Write result.json directly or use this helper for a structured diagram with integrated export.

```bash
python3 "$S/build_result.py" --case-json /input/case.json --diagram-report "$O/ledger.json" --summary "Replace with actual findings and edits" --extra-fields "$W/fields.json" --out "$O/result.json" --strict-contract
```

Supply all custom fields with real values in fields.json or omit that flag if none. For other routes supply actual --svg, --render-report, --chart-report or --edit-report as applicable. Reopen result.json and verify every required field, type, path, source, uncertainty, change record and case ID. Structural checks cannot establish scientific correctness. Mark incomplete deliverables partial and name the gap.
