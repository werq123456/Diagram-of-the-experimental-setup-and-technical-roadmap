# Pure-Vector Experimental Apparatus & Technical Roadmap SVG Patterns

When a work order requires physical apparatus shapes, optical/fluidic benches, local zoom insets, or rich multi-stage roadmap layouts beyond `scripts/roadmap.py`, author clean **100% pure-vector native SVG** (zero `<filter>` / `<feDropShadow>`, editable `<text>`, named Inkscape layers) and export/verify with `scripts/artifact.py render`.

## Flow Color & Line Conventions (Redundant Encoding)
- **Material / Fluid / Gas feed (`#176951`)**: Solid line (2.6–3.0 px) + filled pointed arrowhead.
- **Power / Thermal / Energy (`#9b5421`)**: Long-dash line (`10 4`, 2.4 px) + filled arrowhead.
- **Measurement / Control / Signal (`#345d9a`)**: Dotted/short-dash line (`2 5`, 2.4 px) + open or filled arrowhead.
- **Waste / Exhaust / Purge (`#756456`)**: Solid/dashed brown-gray line ending at an explicit sink/vent symbol.
- **Process Sequence (`#233d5a`)** vs **Prerequisite Dependency (`#73538c`, dashed `7 4`)** vs **Feedback / Retest Loop (`#b02a37`, routed around perimeter)**.

## Reusable Pure-Vector SVG Motifs

### 1. Non-Connecting Crossover Bridge Hop vs. Physical T-Junction
Never leave crossing pipes ambiguous!
```xml
<!-- True physical T-junction (connected): explicit filled dot (r=5) -->
<line x1="300" y1="220" x2="460" y2="220" stroke="#176951" stroke-width="2.8"/>
<line x1="380" y1="220" x2="380" y2="310" stroke="#176951" stroke-width="2.8"/>
<circle cx="380" cy="220" r="5" fill="#176951"/>

<!-- Non-connecting crossover (NOT connected): clean gap or semicircular hop -->
<line x1="300" y1="220" x2="460" y2="220" stroke="#176951" stroke-width="2.8"/>
<path d="M 380,170 L 380,210 A 10,10 0 0 1 380,230 L 380,280"
      fill="none" stroke="#345d9a" stroke-width="2.4"/>
```

### 2. Stirred Reactor / Vessel & Inline Valve / Pump Symbols
```xml
<!-- Cylindrical reactor vessel with liquid meniscus -->
<g id="component-reactor" data-evidence="S1">
  <rect x="420" y="180" width="110" height="120" rx="18" fill="#e6f2f8" stroke="#236589" stroke-width="2.0"/>
  <path d="M 422,235 Q 475,244 528,235 L 528,282 Q 528,298 512,298 L 438,298 Q 422,298 422,282 Z"
        fill="#cde5f2" stroke="none"/>
  <text x="475" y="216" text-anchor="middle" font-size="13" font-weight="700" fill="#182b3a">Reactor</text>
</g>

<!-- Inline bow-tie valve symbol -->
<g id="component-valve1" data-evidence="S1">
  <path d="M 340,212 L 358,222 L 340,232 Z M 376,212 L 358,222 L 376,232 Z"
        fill="#fff2e3" stroke="#925420" stroke-width="1.8" stroke-linejoin="round"/>
</g>
```

### 3. Zoomed Local Detail Callout Inset
```xml
<g id="inset-nozzle" data-evidence="S2">
  <!-- Highlight ring on main apparatus -->
  <circle cx="475" cy="260" r="14" fill="none" stroke="#b02a37" stroke-width="1.8" stroke-dasharray="4 3"/>
  <!-- Tangential zoom guide lines to enlarged inset circle -->
  <line x1="487" y1="252" x2="620" y2="175" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4 3"/>
  <line x1="487" y1="268" x2="620" y2="275" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4 3"/>
  <circle cx="660" cy="225" r="56" fill="#ffffff" stroke="#b02a37" stroke-width="2.0"/>
  <text x="660" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="#b02a37">Enlarged Detail</text>
</g>
```

### 4. Multi-Stage Technical Roadmap Header & Decision Gate Diamond
```xml
<!-- Stage banner with clear phase numbering -->
<g id="stage-1" data-evidence="S1">
  <rect x="40" y="100" width="260" height="32" rx="6" fill="#1e3a5f"/>
  <text x="170" y="121" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff">Stage 1: Material Synthesis</text>
</g>

<!-- Decision gate diamond (closed path for cross-renderer fidelity) -->
<g id="gate-qc" data-evidence="S2">
  <path d="M 520,210 L 585,245 L 520,280 L 455,245 Z" fill="#fff2e3" stroke="#925420" stroke-width="2.0"/>
  <text x="520" y="249" text-anchor="middle" font-size="12" font-weight="700" fill="#182b3a">Purity >= 99%?</text>
</g>
```
