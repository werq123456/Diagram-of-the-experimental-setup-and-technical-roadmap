# Roadmap ledger

```bash
python3 "$SKILL_DIR/scripts/roadmap.py" example.json figure.svg --report figure-evidence.json
```

The ledger represents supported items and their graphic placement. Sources are declared once and referred to by stable IDs. Consult [the synthetic apparatus ledger](../examples/setup.json) for a complete file. Use simple unique ASCII IDs such as `chamber-2`. Labels may use Unicode and explicit newlines.

| Key | Contract |
|---|---|
| `mode` | `apparatus` or `workflow`. |
| `input_id`, `title`, `subtitle` | Input identity, visible title and optional subtitle. |
| `canvas` | `[width,height]` in CSS pixels from the top-left origin. |
| `sources` | `[{id,file,locator,version?,notes?}]`. Keep exact source locators and known version/checksum. |
| `frames` | Optional `[{id,label,box:[x,y,w,h],fill?,evidence:[…]}]`. Drawn underneath the components. Work for physical regions or roadmap stages. |
| `components` | `[{id,label,kind,at:[cx,cy] or grid:[col,row],size:[w,h]?,frame?,detail?,step?,ports?,evidence:[…],uncertainty?}]`. Layout defaults to `grid_origin:[160,175]` and `grid_pitch:[250,128]`. |
| `ports` | Optional list on each component with `id`, `side` (`left/right/top/bottom`), `offset` (0..1 along a side, default 0.5), `role` (`in/out/both`), and optional `kind`, `label`, `evidence`. Use source-described labels. Port positions are graphic hints, unless the source establishes exact positions. |
| `connections` | `[{id,from,to,kind,direction,via?,label_at?,label?,condition?,recycle?,evidence:[…],uncertainty?}]`. Endpoints are either ["component","port"] or a component ID. Use explicit ports for apparatus flows except diagram junctions or documented unknown ports. Directions are `forward`, `both`, `none`. `via` is a list of interior polyline waypoints from source to destination. |
| `legend_at`, `legend_title`, `flow_labels` | Optional key origin/title and local wording. The key uses the actual line and arrow styles in the SVG. `legend:false` is available for a separately composed key. |

Component kinds are `reservoir`, `vessel`, `pump`, `valve`, `sensor`, `controller`, `device`, `source`, `sink`, `junction`, `input`, `step`, `decision`, `milestone`, and `output`. Kind and label are separate fields. The editable glyphs communicate function or process role; use native detail geometry for fidelity beyond these glyphs. An unknown item can use the generic device/step kind, an uncertainty field and the source's actual wording.

| Connection | Style and use |
|---|---|
| `material` | Green solid stroke. Connects a source-described material feed, branch, drain or return. |
| `power` | Orange long dash. Electrical power or energy. |
| `signal` | Blue dotted stroke. Measurement, control or data. |
| `assembly` | Neutral solid link without arrow. Physical association only. |
| `sequence` | Navy solid arrow. Process order when `direction` is `forward`. |
| `dependency` | Purple dashed line. Workflow prerequisite or dependence. |
| `uncertain` | Neutral dotted line without arrow. The relationship or direction is unresolved. Explain it in the ledger. |

A source-defined `junction` draws a dot and adds that symbol to the key. A clear crossover has a short vector gap in one stroke and leaves both routes and their arrowheads intact. The report records each crossing or incidental touch, including those at a waypoint, in `route_contacts`. Close contacts and collinear overlaps remain visible for review. Use `via` to separate these routes or add a junction when the source supports one. A branch leaving a documented decision should have the original condition as `condition` or a visible `label`. Set `recycle:true` on documented return flows. Make optional `step` values unique and preserve the source numbering. For a workflow without named ports, the first and last waypoints select the attachment sides. Named ports retain their declared positions. For instance:

```json
{
  "id": "quality-feedback",
  "from": "review",
  "to": "prepare",
  "kind": "sequence",
  "direction": "forward",
  "condition": "Revision required",
  "recycle": true,
  "via": [[850, 420], [175, 420]],
  "evidence": ["workorder-gate"]
}
```

The report retains every source, frame, component and connection, including the actual rendered polylines and warnings. SVG includes `frame-ID`, `component-ID`, `port-COMPONENT--PORT` and `connection-ID` with source links. Check that allowed port roles match flow direction, all numbered nodes align with the source, true junctions are visually distinct, no route runs through an unrelated component, and text and legends fit the final display.

## Optional table binding and export

Add a source entry with id, file, locator and version. Resolve files relative to the spec or give absolute paths. Add this property inside the relevant object, replacing the example keys.

```json
{"bind":{"from":{"source":"links","key":"id","match":"feed-to-pump","column":"from"}}}
```

Use original UTF-8 CSV or TSV headers and a unique row key. Omit a numeric field to load it from the table on each run. An explicit value is an assertion. Structural fields must be declared and are checked for agreement. Use from and to with component/port in the table and [component, port] in the spec. Check kind and direction in the same way. Set symbols to true for abstract equipment glyphs, or override symbol per component. Small or detailed boxes may omit a symbol to protect the label.

The report records file digests, cells, line numbers and raw values under sources and source_checks. Optional source sha256 pins a revision. A missing bound file, ambiguous key or disagreement stops generation. Check warnings for unavailable unbound sources manually. For prose, use locators and inspect the actual pages. Do not create a table from the drawing itself to claim independent evidence.

Append --export --dpi 300 to render beside the SVG. Check export.verdict, PNG pixel dimensions, PDF page size and source hash. Re-render after any edit.
