# Experimental Setup and Research Workflow Diagrams

A source-linked Agent Skill for named equipment interfaces, process order, decision paths, and editable figures. The drawing helper takes a verified ledger and builds a layered SVG, a matching key, and a map that links each component or connection to its source. Separate helpers perform narrow SVG edits, plot supplied tables and check real PDF/PNG exports.

## Quickstart

Open [SKILL.md](SKILL.md) with the work order and original source files. In Harbor, inputs are under `/input` and final outputs under `/app/output`. Python 3.9+ runs the roadmap helper without packages. Install [requirements.txt](requirements.txt) for the export and chart helpers in a standalone environment. Inkscape or CairoSVG can be used when already installed for better coverage of some SVG features. The SVG source uses DejaVu Sans and a Noto fallback. Choose a font present in the target environment when required.

### Demonstration with fictional equipment

[Example instructions](examples/input.md) · [Example ledger](examples/setup.json) · [Example editable SVG](examples/setup.svg)

```bash
python scripts/roadmap.py examples/setup.json out/setup.svg --report out/evidence.json
python scripts/artifact.py render out/setup.svg out/setup --dpi 180 --report out/export.json
python scripts/artifact.py edit-text out/setup.svg out/relabeled.svg \
  --id component-reader --before "Readout" --after "Measurement display" --report out/change.json
```

The demonstration is synthetic. The same helpers can be run on a different source ledger. The emitted report records unresolved evidence or layout warnings for the Agent to address. Use [the ledger reference](references/roadmap-ledger.md) for structured inputs and [the recipes](references/source-and-export.md) for edit, chart and export workflows.

## Limitations and maintenance

Source interpretation, exact equipment illustration and final visual quality remain the Agent's responsibility. The ledger provides straight and orthogonal routing; edit waypoints to separate dense flows. Use native tools for multi-page, richly typeset or exact mechanical drawings. Version 1.0.0. The standalone artifact and chart helpers use the same verified export and table routines as the companion Biological Mechanism and Pathway Mapping repository. This repository includes its own copies and can run offline. Regenerate `examples/setup.svg` after changes to its ledger or the renderer.
