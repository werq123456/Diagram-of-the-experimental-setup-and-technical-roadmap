# Work order recipes

## Source-preserving edit

Identify the required change from the case and preserve the exact original version. Inspect the original SVG/group IDs first. When the editable source is Office, draw.io or another native format, change the requested objects in a copy of that source with a compatible editor and export from there. When the only source is raster/PDF, disclose that fact and distinguish an editable reconstruction from a native edit.

```bash
python3 "$SKILL_DIR/scripts/artifact.py" inspect original.svg --report before.json
python3 "$SKILL_DIR/scripts/artifact.py" edit-text original.svg updated.svg \
  --id requested-group --before "Original text" --after "Updated text" --report change.json
```

The edit helper is for one exact `text` or `tspan` segment under an element ID. The check restores that segment in a verification copy and compares canonical XML with the original. For changes affecting several objects or text fragments, use structured SVG or native editing and record the actual IDs/fields changed. Compare unedited surrounding panels, dimensions, transforms and styles. Inspect both previews at the target size and ensure the requested change survived export and remains editable.

## Chart from original values

`chart.py` draws a tidy CSV/TSV into editable SVG. Axis/group order is first-seen for categories, and numeric lines sort by x. The helper records row numbers, selected columns, series styles, units via axis labels and source SHA-256. For grouped bars use a discrete x field. For confidence limits, use source endpoints. For another interval convention, extract and label the supported endpoints or choose a case-specific plotting script. When the input is a sheet, extract from the recorded worksheet and cell range. Record any conversion, exclusion or aggregation. Verify the actual values and legend in the result.

```bash
python3 "$SKILL_DIR/scripts/chart.py" table.csv chart.svg --report chart-data.json \
  --kind line --x time --x-type number --y response --series group \
  --lower lower --upper upper --title "Measured response" \
  --xlabel "Time (source unit)" --ylabel "Response (source unit)"
```

## Export and final verification

```bash
python3 "$SKILL_DIR/scripts/artifact.py" render updated.svg final/updated --dpi 300 \
  --report final/export.json --expect-text "Updated text"
```

Use `--width-px` instead of `--dpi` if the contract gives a pixel width. Compare the resulting height and PDF points with the requested sizing. The default chooses Inkscape, CairoSVG or PyMuPDF as installed. Keep fonts installed with the required glyph coverage and inspect the actual saved output. The report lists selected renderer, text and font observations, assets, PDF geometry and PNG size. A font substitution is acceptable only if it meets the case's requirements. If there are missing glyphs, transparency/hatch differences or active/native SVG features, use the native editor's exporter or another installed compatible tool and document the actual result. Keep the original editable labels and group structure in the delivered source.

For a multi-panel result, verify each panel and its label, source map and path. Keep the manifest fields in `case.json` and make all reported paths resolve to delivered files. Use only local copies of dependencies needed to open the source or preserve relative references when sharing assets is allowed.
