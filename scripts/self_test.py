#!/usr/bin/env python3
"""Offline End-to-End Self-Test Suite for experimental-setup-and-research-workflow.

Verifies all 5 core capabilities offline:
  1. Single-command source intake + intake_summary.md (source_intake.py)
  2. Apparatus mode SVG with explicit ports, material/signal flows & render (roadmap.py + artifact.py)
  3. Workflow/technical-roadmap mode SVG with numbered stages, decision gate & feedback loop + render
  4. Source-preserving surgical SVG edit-batch (canonical XML revert check) + chart.py + multi-panel compose
  5. Dynamic result.json contract check (build_result.py) + Harbor submission constraint check.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
EXAMPLES = ROOT / "examples"


def run(cmd: list[str], expect_ok: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if expect_ok and proc.returncode != 0:
        raise RuntimeError(
            f"Command failed (rc={proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    if (not expect_ok) and proc.returncode == 0:
        raise RuntimeError(f"Expected failure but succeeded: {' '.join(cmd)}")
    return proc


def check_package_constraints() -> dict:
    files = []
    bad_ext = {".pptx", ".potx", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".pyc", ".xlsx", ".docx"}
    total_bytes = 0
    for p in ROOT.rglob("*"):
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.is_symlink():
            raise RuntimeError(f"Symlink forbidden: {p}")
        if p.is_file():
            if p.name.startswith("."):
                continue
            size = p.stat().st_size
            if size > 500 * 1024:
                raise RuntimeError(f"File exceeds 500 KB: {p} ({size} B)")
            if p.suffix.lower() in bad_ext:
                raise RuntimeError(f"Binary artifact forbidden: {p}")
            p.read_text(encoding="utf-8")
            total_bytes += size
            files.append(str(p.relative_to(ROOT)))
    if len(files) > 50:
        raise RuntimeError(f"Too many files: {len(files)} > 50")
    if total_bytes > 2 * 1024 * 1024:
        raise RuntimeError(f"Total size > 2 MB: {total_bytes}")
    for req in ("SKILL.md", "SUBMISSION.md", "GITHUB_URL.txt", "README.md"):
        if req not in files:
            raise RuntimeError(f"Missing required root file: {req}")
    return {"ok": True, "file_count": len(files), "total_bytes": total_bytes}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--save-preview-dir", type=Path, default=None)
    args = ap.parse_args()

    summary: dict = {}
    with tempfile.TemporaryDirectory(prefix="ch4-selftest-") as tmp:
        work = Path(tmp)
        inp = work / "input"
        inp.mkdir()
        shutil.copy2(EXAMPLES / "input.md", inp / "input.md")
        shutil.copy2(EXAMPLES / "setup.json", inp / "setup.json")

        csv_path = inp / "tracer_response.csv"
        csv_path.write_text(
            "time_min,group,absorbance,ci_low,ci_high\n"
            "0,Baseline,0.05,0.03,0.07\n"
            "5,Baseline,0.42,0.37,0.47\n"
            "10,Baseline,0.78,0.72,0.84\n"
            "0,Optimized,0.05,0.03,0.07\n"
            "5,Optimized,0.68,0.62,0.74\n"
            "10,Optimized,0.95,0.90,1.00\n",
            encoding="utf-8",
        )

        # 1. Source intake
        intake_dir = work / "intake"
        run([sys.executable, "-B", str(SCRIPTS / "source_intake.py"),
             "inspect", "--input-dir", str(inp), "--work-dir", str(intake_dir)])
        assert (intake_dir / "intake_summary.md").is_file()
        intake_rep = json.loads((intake_dir / "intake_report.json").read_text(encoding="utf-8"))
        assert len(intake_rep["source_hashes"]) == 3
        summary["1_source_intake"] = {
            "status": "PASS",
            "summary_md_created": True,
            "files_hashed": len(intake_rep["source_hashes"]),
        }

        # 2. Apparatus SVG via roadmap.py + render & zero-filter audit
        app_svg = work / "panel_a_apparatus.svg"
        app_rep_json = work / "apparatus_evidence.json"
        run([sys.executable, "-B", str(SCRIPTS / "roadmap.py"),
             str(EXAMPLES / "setup.json"), str(app_svg), "--report", str(app_rep_json)])
        app_rep = json.loads(app_rep_json.read_text(encoding="utf-8"))
        inv_json = work / "app_inv.json"
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"),
             "inspect", str(app_svg), "--report", str(inv_json)])
        inv = json.loads(inv_json.read_text(encoding="utf-8"))
        assert inv["filter_elements"] == 0

        app_rnd_json = work / "app_render.json"
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"),
             "render", str(app_svg), str(work / "panel_a_apparatus"),
             "--dpi", "200", "--expect-text", "Metering pump", "--expect-text", "Observation cell",
             "--report", str(app_rnd_json)])
        ar = json.loads(app_rnd_json.read_text(encoding="utf-8"))
        assert ar["verdict"] == "PASS"
        summary["2_apparatus_and_render"] = {
            "status": "PASS",
            "filter_elements": inv["filter_elements"],
            "route_contacts": len(app_rep.get("route_contacts", [])),
            "overlapping_route_pairs": len(app_rep.get("overlapping_route_pairs", [])),
            "renderer": ar["renderer"],
            "verdict": ar["verdict"],
        }

        # 3. Workflow / technical roadmap mode with numbered stages, decision gate & feedback loop
        wf_spec = {
            "mode": "workflow",
            "input_id": "synthetic-roadmap-v1",
            "title": "Two-Stage Synthesis & Validation Roadmap",
            "canvas": [1080, 520],
            "sources": [{"id": "S1", "file": "examples/input.md", "locator": "Items 1-4"}],
            "frames": [
                {"id": "st1", "label": "Stage 1: Preparation", "box": [30, 100, 460, 260], "fill": "#eef5fa", "evidence": ["S1"]},
                {"id": "st2", "label": "Stage 2: Verification", "box": [530, 100, 520, 260], "fill": "#f4f1fa", "evidence": ["S1"]},
            ],
            "components": [
                {"id": "prep", "label": "Sample Prep", "kind": "step", "step": "1", "at": [150, 220], "frame": "st1", "evidence": ["S1"]},
                {"id": "synth", "label": "Flow Reaction", "kind": "step", "step": "2", "at": [380, 220], "frame": "st1", "evidence": ["S1"]},
                {"id": "gate", "label": "QC >= 99%?", "kind": "decision", "step": "3", "at": [660, 220], "size": [150, 82], "frame": "st2", "evidence": ["S1"]},
                {"id": "out", "label": "Validated Batch", "kind": "output", "step": "4", "at": [925, 220], "frame": "st2", "evidence": ["S1"]},
            ],
            "connections": [
                {"id": "c1", "from": "prep", "to": "synth", "kind": "sequence", "direction": "forward", "evidence": ["S1"]},
                {"id": "c2", "from": "synth", "to": "gate", "kind": "sequence", "direction": "forward", "evidence": ["S1"]},
                {"id": "c3", "from": "gate", "to": "out", "kind": "sequence", "direction": "forward", "condition": "Pass", "evidence": ["S1"]},
                {"id": "c4", "from": "gate", "to": "prep", "kind": "sequence", "direction": "forward", "condition": "Retest", "recycle": True, "via": [[660, 395], [150, 395]], "evidence": ["S1"]},
            ],
            "legend_at": [30, 455],
        }
        wf_json = work / "workflow.json"
        wf_json.write_text(json.dumps(wf_spec, indent=2), encoding="utf-8")
        wf_svg = work / "workflow.svg"
        wf_rep = work / "workflow_evidence.json"
        run([sys.executable, "-B", str(SCRIPTS / "roadmap.py"), str(wf_json), str(wf_svg), "--report", str(wf_rep)])
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"), "render", str(wf_svg), str(work / "workflow"), "--dpi", "180", "--expect-text", "Validated Batch", "--report", str(work / "wf_render.json")])
        # A direct bypass must avoid the intervening component and show both texts.
        wf_spec["connections"] = [{"id":"skip","from":"prep","to":"gate","kind":"sequence",
                                  "direction":"forward","label":"Review","condition":"Approved","evidence":["S1"]}]
        wf_json.write_text(json.dumps(wf_spec),encoding="utf-8")
        bypass = work/"bypass.svg"
        run([sys.executable, "-B", str(SCRIPTS/"roadmap.py"), str(wf_json), str(bypass), "--report", str(wf_rep)])
        assert "Review (Approved)" in bypass.read_text(encoding="utf-8")
        assert not any("crosses unrelated" in w for w in json.loads(wf_rep.read_bytes())["warnings"])
        summary["3_workflow_roadmap"] = {"status": "PASS", "verdict": "PASS"}

        # 4. Source-preserving surgical edit-batch + chart.py + multi-panel A+B compose & render
        edits_file = work / "edits.json"
        edits_file.write_text(json.dumps({
            "edits": [
                {"op": "text", "id": "component-pump", "before": "Metering pump", "after": "Syringe pump"},
                {"op": "attr", "id": "component-pump", "attr": "data-checked", "after": "true"},
            ]
        }), encoding="utf-8")
        edited_svg = work / "panel_a_edited.svg"
        edit_rep_json = work / "edit_report.json"
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"),
             "edit-batch", str(app_svg), str(edits_file), str(edited_svg), "--report", str(edit_rep_json)])
        er = json.loads(edit_rep_json.read_text(encoding="utf-8"))
        assert er["other_xml_changes"] is False

        chart_svg = work / "panel_b_chart.svg"
        chart_rep_json = work / "chart_report.json"
        run([sys.executable, "-B", str(SCRIPTS / "chart.py"),
             str(csv_path), str(chart_svg), "--report", str(chart_rep_json),
             "--kind", "line", "--x", "time_min", "--x-type", "number", "--y", "absorbance",
             "--series", "group", "--lower", "ci_low", "--upper", "ci_high",
             "--title", "Tracer Breakthrough Curve (n=3)", "--xlabel", "Time (min)", "--ylabel", "Absorbance (AU)"])

        composed_svg = work / "figure_multipanel.svg"
        comp_rep_json = work / "compose_report.json"
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"),
             "compose", "--panel", f"A={edited_svg}", "--panel", f"B={chart_svg}",
             "--cols", "2", "--title", "Tracer Observation Apparatus & Breakthrough Profile",
             "--out", str(composed_svg), "--report", str(comp_rep_json)])
        comp_rnd_json = work / "composed_render.json"
        run([sys.executable, "-B", str(SCRIPTS / "artifact.py"),
             "render", str(composed_svg), str(work / "figure_multipanel"),
             "--dpi", "200", "--expect-text", "Syringe pump", "--expect-text", "Absorbance",
             "--report", str(comp_rnd_json)])
        cmpr = json.loads(comp_rnd_json.read_text(encoding="utf-8"))
        assert cmpr["verdict"] == "PASS"
        summary["4_edit_chart_compose"] = {
            "status": "PASS",
            "edit_other_xml_changes": er["other_xml_changes"],
            "composed_pixel_size": cmpr["pixel_size"],
            "verdict": cmpr["verdict"],
        }

        # 5. Dynamic result.json contract check
        case_json = work / "case.json"
        case_json.write_text(json.dumps({
            "case_id": "synthetic-ch4-apparatus-case",
            "output_contract": ["editable_svg", "rendered_pdf", "rendered_png", "evidence_map", "change_records", "uncertainties"],
        }), encoding="utf-8")
        res_json = work / "result.json"
        run([sys.executable, "-B", str(SCRIPTS / "build_result.py"),
             "--case-json", str(case_json), "--svg", str(composed_svg),
             "--diagram-report", str(app_rep_json), "--render-report", str(comp_rnd_json),
             "--chart-report", str(chart_rep_json), "--edit-report", str(edit_rep_json),
             "--intake-json", str(intake_dir / "intake_report.json"), "--out", str(res_json)])
        res_data = json.loads(res_json.read_text(encoding="utf-8"))
        assert res_data["contract_check"]["all_verified"] is True
        assert res_data["diagram_summary"]["components_total"] == len(app_rep["components"]) > 0
        assert res_data["diagram_summary"]["connections_total"] == len(app_rep["connections"]) > 0
        summary["5_contract_and_packaging"] = {"status": "PASS", "contract_all_verified": True}

        if args.save_preview_dir:
            args.save_preview_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(work / "figure_multipanel.png", args.save_preview_dir / "ch4_multipanel.png")
            shutil.copy2(work / "workflow.png", args.save_preview_dir / "ch4_workflow.png")

    summary["package_constraints"] = check_package_constraints()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
