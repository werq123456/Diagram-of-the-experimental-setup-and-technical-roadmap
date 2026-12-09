---
name: experimental-setup-and-research-workflow
description: Create, reconstruct, or edit source-grounded scientific apparatus and technical roadmap figures. Use for equipment and port maps, material or signal routing, stage and process roadmaps, source-preserving figure edits, or charts from supplied data when editable sources and verified exports are required.
---

# Experimental setup and research workflow diagrams

Convert the actual work order and sources into editable, source-linked figures. Assemble the result contract and show what was checked.

## Read the inputs and plan the figures

- In Harbor, read `/input/case.json`, the supplied `task.md`, the actual files and `environment/resources.yaml` when provided. Keep scratch files in `/app/work` and final artifacts in `/app/output`. Resolve helper files relative to this `SKILL.md` (installed under `/skills/weekly-skill`). Read the original `output_contract` and create an honest provisional `result.json` with the original `case_id` and expected field types. Use the work order's filenames, panel IDs, formats and required edits.
- Identify which panels represent physical apparatus, process order, research dependencies, a chart or an edit of an existing figure. Build an evidence ledger. Capture original file identity/version or hash and exact figure/page, section/step, table row/column, or SVG object ID. Inspect rendered PDF pages and figure legends with the text when information is graphical. Check labels, units, line conventions and legible OCR against the original image. A mismatched case title or dataset label does not change the actual source facts.
- For each panel record required items and relationships, the strongest source locator, target output and verification. Omit unsupported details or label them unresolved and record why. Treat missing material, ambiguity and actual tool failure as distinct states.

## Build the editable source

**Apparatus.** Inventory distinct components, counts, labels, interfaces and physical containment. Record connections as source component/port → destination component/port, with the supported direction, medium or signal, source and qualifiers. Keep a junction, crossing and shared physical region distinct. Identify the actual feed, outlet and waste endpoints if the source defines them. Compare port and medium types, the drawn connection sign, physical layout and the source legend. Where source specifies a connection but no port, flag it visibly and explain the geometry in the ledger. Add a scale or operating value only if the source supplies it and the work order needs it.

**Technology roadmap.** Extract the source procedure or research plan into stages with their inputs, tasks, gates, outputs and dependencies. Preserve source step numbers. Align parallel branches and label decision outcomes, merge conditions and returns. Follow the source's link direction and order before grouping by stage. Distinguish what is required to proceed from steps that happen in sequence. Use a clear route for feedback or retest and preserve unresolved temporal links as uncertainty.

**Helper.** Use [the roadmap ledger reference](references/roadmap-ledger.md) for `scripts/roadmap.py`. It generates named SVG layers and an auditable evidence map. It checks typed equipment ports and direction, gives workflow steps a consistent layout, and surfaces route crossings, overlaps and unlabeled decision branches. Open the preview and correct warnings by editing the ledger. Where exact source glyphs, special panels or layout constraints exceed the helper, write native SVG with equivalent editable groups and evidence IDs or edit the original file in its native format.

**Figure edits and charts.** See [source and export recipes](references/source-and-export.md). For edits, inventory the original, make a copy, apply the requested changes to the relevant objects and compare before/after SVG or native objects and previews. Preserve unedited labels, glyphs, order, geometry, transforms and linked assets. For charts, use actual supplied source rows, preserve units and uncertainty semantics, and document all transformations and the mapping to marks. Transcribe carefully from the primary source only when a machine-readable table is absent. Keep blanks and unresolvable data explicit.

## Check and deliver

1. Verify the final drawings against the inputs from both directions. Every required component, stage and link should appear with a source locator and every displayed assertion should be supported. Follow material/energy/information arrows end to end. Trace decision outcomes and retest/merge paths. Compare numeric labels, units, intervals and legend encodings against the source.
2. Keep layered editable sources with editable labels. Export the requested formats. `scripts/artifact.py render` opens SVG, makes a real PDF and rasterizes that PDF to PNG. Verify the requirements for canvas, physical PDF size, pixel dimensions, DPI, color, font and glyph coverage, and asset references. Inspect the rendered view for clipped text, line/port ambiguities and readability. When an export route fails or drops data, retry with an installed native renderer and review again.
3. Finish `/app/output/result.json` with the actual `case_id` and every field in the original contract. Include actual paths and case status, source and version records with component/port/object IDs, data mappings, changes, uncertainty, and measured export checks. Reopen the JSON, resolve paths, and open the reported files. If an input is missing or a format cannot be produced, retain completed artifacts and state what remains partial.

[Quickstart and labeled example](README.md). The roadmap helper needs Python 3.9+ only. SVG exports use lxml and PyMuPDF, with Inkscape or CairoSVG available as alternative converters. Table charting uses Matplotlib 3.6+.
