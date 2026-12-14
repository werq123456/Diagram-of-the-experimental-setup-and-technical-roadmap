#!/usr/bin/env python3
"""Build a source-linked, layered SVG of equipment connections or process dependencies."""

import argparse
import json
import math
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from source_map import resolve, digest

SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
ET.register_namespace("", SVG)
ET.register_namespace("inkscape", INK)
VERSION = "1.1.0"
FONT = "DejaVu Sans, Noto Sans, sans-serif"
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*\Z")
HEX = re.compile(r"#[a-fA-F0-9]{6}\Z")
SIDES = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}
FLOWS = {
    "material": ("Material flow", "#176951", "", 2.8),
    "power": ("Power / energy", "#9b5421", "10 4", 2.5),
    "signal": ("Measurement / control", "#345d9a", "2 5", 2.7),
    "assembly": ("Physical association", "#677584", "", 1.7),
    "sequence": ("Process sequence", "#233d5a", "", 2.5),
    "dependency": ("Dependency", "#73538c", "7 4", 2.4),
    "uncertain": ("Unresolved connection", "#6e6f79", "2 5", 2.4),
}
SYMBOLS = {
    "reservoir": ("#e6f2f8", "#236589", 6),
    "vessel": ("#e6f2f8", "#236589", 20),
    "pump": ("#e5f4ea", "#217058", 10),
    "valve": ("#fff2e3", "#925420", 6),
    "sensor": ("#edeaf7", "#635190", 8),
    "controller": ("#edeaf7", "#635190", 8),
    "device": ("#eaf0f5", "#455f76", 8),
    "source": ("#e6f2f8", "#236589", 20),
    "sink": ("#f2eee9", "#756456", 16),
    "junction": ("#32475b", "#32475b", 0),
    "input": ("#e6f2f8", "#236589", 20),
    "step": ("#e5f4ea", "#217058", 10),
    "decision": ("#fff2e3", "#925420", 0),
    "milestone": ("#edeaf7", "#635190", 4),
    "output": ("#e8eef5", "#395874", 18),
}
APPARATUS_FLOWS = {"material", "power", "signal", "assembly"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numeric(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def vector(item, length):
    return isinstance(item, (list, tuple)) and len(item) == length and all(map(numeric, item))


def index(items, description):
    indexed = {}
    for item in items:
        ident = item["id"]
        require(isinstance(ident, str) and IDENTIFIER.fullmatch(ident),
                f"{description}: invalid identifier {ident!r}")
        require(ident not in indexed, f"{description}: duplicate identifier {ident}")
        indexed[ident] = item
    return indexed


def project(spec):
    width, height = spec["canvas"]
    require(vector(spec["canvas"], 2) and width > 0 and height > 0, "Invalid canvas")
    require(spec["mode"] in {"apparatus", "workflow"}, "Expected apparatus or workflow mode")
    require(isinstance(spec["title"], str) and spec["title"].strip(), "Missing title")
    sources = index(spec["sources"], "sources")
    frames = index(spec.get("frames", []), "frames")
    nodes = index((dict(item) for item in spec["components"]), "components")
    edges = index(spec["connections"], "connections")
    require(sources and nodes, "Source records and components are required")
    for key, source in sources.items():
        for field in ("file", "locator"):
            require(isinstance(source.get(field), str) and source[field].strip(),
                    f"{key}: source {field} is missing")
    for item in [*frames.values(), *nodes.values(), *edges.values()]:
        evidence = item.get("evidence", [])
        require(isinstance(evidence, list) and all(key in sources for key in evidence),
                f"{item['id']}: all evidence IDs must resolve")
        require(evidence or item.get("uncertainty"),
                f"{item['id']}: supply evidence or explain the missing information")
    for key, frame in frames.items():
        require(vector(frame["box"], 4), f"{key}: invalid frame box")
        x, y, w, h = frame["box"]
        require(w > 0 and h > 0 and x >= 0 and y >= 0 and x+w <= width and y+h <= height,
                f"{key}: frame extends past the canvas")
        require(HEX.fullmatch(frame.get("fill", "#f1f5f8")), f"{key}: invalid frame fill")
    origin, pitch = spec.get("grid_origin", [160, 175]), spec.get("grid_pitch", [250, 128])
    require(vector(origin, 2) and vector(pitch, 2), "Grid origin and pitch must be XY pairs")
    uses = {}
    for key, item in nodes.items():
        kind = item["kind"]
        require(kind in SYMBOLS, f"{key}: unsupported component kind {kind}")
        require(isinstance(item["label"], str) and item["label"].strip(), f"{key}: missing label")
        require(("at" in item) != ("grid" in item), f"{key}: supply one position, at or grid")
        if "grid" in item:
            require(vector(item["grid"], 2), f"{key}: invalid grid position")
            item["at"] = [a+b*c for a, b, c in zip(origin, pitch, item["grid"])]
        default_size = [14, 14] if kind == "junction" else [184, 72]
        require(vector(item["at"], 2) and vector(item.get("size", default_size), 2),
                f"{key}: invalid component position or size")
        x, y = item["at"]
        w, h = item.setdefault("size", default_size)
        require(w > 0 and h > 0 and w/2 <= x <= width-w/2 and h/2 <= y <= height-h/2,
                f"{key}: component extends past the canvas")
        require(item.get("frame") is None or item["frame"] in frames,
                f"{key}: unknown frame")
        if "step" in item:
            step = str(item["step"])
            require(step not in uses, f"{key}: step label {step!r} repeats {uses.get(step)}")
            uses[step] = key
    for node in nodes.values():
        for key, port in index(node.get("ports", []), f"{node['id']} ports").items():
            require(port["side"] in SIDES, f"{node['id']}/{key}: invalid port side")
            offset = port.get("offset", 0.5)
            require(numeric(offset) and 0 <= offset <= 1, f"{node['id']}/{key}: offset outside side")
            require(port.get("role", "both") in {"in", "out", "both"},
                    f"{node['id']}/{key}: bad port role")
            require(port.get("kind") is None or port["kind"] in APPARATUS_FLOWS,
                    f"{node['id']}/{key}: bad port kind")
            require(all(reference in sources for reference in port.get("evidence", [])),
                    f"{node['id']}/{key}: unknown evidence")
    return sources, frames, nodes, edges


def point_for_port(node, side, fraction):
    x, y = node["at"]
    w, h = node["size"]
    dx, dy = SIDES[side]
    if dx:
        return (x+dx*w/2, y+h*(fraction-0.5)), (dx, dy)
    return (x+w*(fraction-0.5), y+dy*h/2), (dx, dy)


def endpoint_node(value):
    if isinstance(value, str):
        return value, None
    require(isinstance(value, list) and len(value) == 2, f"Invalid endpoint {value!r}")
    return tuple(value)


def endpoint(node, port_id, other, edge, role):
    if port_id is not None:
        authored = {p["id"]: p for p in node.get("ports", [])}
        require(port_id in authored, f"{edge['id']}: unknown port {node['id']}/{port_id}")
        port = authored[port_id]
        require(port.get("kind") in {None, edge["kind"]} or edge["kind"] == "uncertain",
                f"{edge['id']}: {edge['kind']} connection does not match {node['id']}/{port_id}")
        if edge["direction"] != "none":
            accepted = {"both"} if edge["direction"] == "both" else {"both", role}
            require(port.get("role", "both") in accepted,
                    f"{edge['id']}: flow direction conflicts with {node['id']}/{port_id}")
        return point_for_port(node, port["side"], port.get("offset", 0.5))
    if edge["kind"] in APPARATUS_FLOWS and node["kind"] != "junction":
        require(edge.get("uncertainty"), f"{edge['id']}: specify both apparatus ports or document uncertainty")
    x, y = node["at"]
    tx, ty = other
    w, h = node["size"]
    if abs(tx-x)/w >= abs(ty-y)/h:
        side = "right" if tx >= x else "left"
    else:
        side = "bottom" if ty >= y else "top"
    return point_for_port(node, side, 0.5)


def advance(point, direction, length):
    return (point[0]+direction[0]*length, point[1]+direction[1]*length)


def segment_enters_port(start, stop, normal):
    return sum((b-a)*value for a, b, value in zip(start, stop, normal)) > 0


def auto_route(start, end, start_normal, end_normal):
    lead = min(22, max(4, math.dist(start, end)/4))
    a, b = advance(start, start_normal, lead), advance(end, end_normal, lead)
    if start_normal[0] and end_normal[0]:
        x = (a[0]+b[0])/2
        turns = [(x, a[1]), (x, b[1])]
    elif start_normal[1] and end_normal[1]:
        y = (a[1]+b[1])/2
        turns = [(a[0], y), (b[0], y)]
    elif start_normal[0]:
        turns = [(b[0], a[1])]
    else:
        turns = [(a[0], b[1])]
    return [start, a, *turns, b, end]


def crosses_box(start, stop, item):
    x, y = item["at"]
    w, h = item["size"]
    first, last = 0.0, 1.0
    for a, b, low, high in zip(start, stop, (x-w/2+2, y-h/2+2), (x+w/2-2, y+h/2-2)):
        if a == b:
            if a <= low or a >= high:
                return False
        else:
            lo, hi = sorted(((low-a)/(b-a), (high-a)/(b-a)))
            first, last = max(first, lo), min(last, hi)
    return first < last


EPS = 1e-7


def subtract(a, b):
    return a[0]-b[0], a[1]-b[1]


def cross(a, b):
    return a[0]*b[1]-a[1]*b[0]


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]


def stroke_route(route):
    """Remove only forward-collinear points for detecting and drawing crossings."""
    points = []
    for stop in route:
        while len(points) >= 2:
            before, vertex = points[-2:]
            first, second = subtract(vertex, before), subtract(stop, vertex)
            if abs(cross(first, second)) > EPS or dot(first, second) <= 0:
                break
            points.pop()
        points.append(stop)
    return points


def meeting(a, b, c, d):
    first, second, offset = subtract(b, a), subtract(d, c), subtract(c, a)
    denom = cross(first, second)
    if abs(denom) > EPS:
        t, u = cross(offset, second)/denom, cross(offset, first)/denom
        if -EPS <= t <= 1+EPS and -EPS <= u <= 1+EPS:
            kind = "crossing" if EPS < t < 1-EPS and EPS < u < 1-EPS else "touch"
            return kind, advance(a, first, t)
    elif abs(cross(offset, first)) <= EPS:
        length_squared = dot(first, first)
        ends = sorted(dot(subtract(p, a), first)/length_squared for p in (c, d))
        lo, hi = max(0, ends[0]), min(1, ends[1])
        if hi-lo > EPS:
            return "overlap", None
        if hi >= lo-EPS:
            return "touch", advance(a, first, lo)
    return None


def declared_junction_at(point, first, second):
    return any(key == other_key and math.dist(point, a) < EPS and math.dist(point, b) < EPS
               for key, a in first for other_key, b in second)


def connection_contacts(routes, edges):
    contacts, overlaps = [], []
    endpoints = {key: [(endpoint_node(edges[key]["from"]), points[0]),
                       (endpoint_node(edges[key]["to"]), points[-1])]
                 for key, points in routes.items()}
    ordered = list(routes.items())
    for index, (key, route) in enumerate(ordered):
        for other, candidate in ordered[index+1:]:
            pair = [key, other]
            points = []
            for segment, (a, b) in enumerate(zip(route, route[1:])):
                for other_segment, (c, d) in enumerate(zip(candidate, candidate[1:])):
                    hit = meeting(a, b, c, d)
                    if hit is None:
                        continue
                    kind, point = hit
                    if kind == "overlap":
                        if pair not in overlaps:
                            overlaps.append(pair)
                        continue
                    if (declared_junction_at(point, endpoints[key], endpoints[other])
                            or any(math.dist(point, p) < EPS for p in points)):
                        continue
                    points.append(point)
                    contacts.append({"connections": pair, "point": point,
                                     "type": kind, "first_segment": segment,
                                     "second_segment": other_segment})
    return contacts, overlaps


def crossing_gaps(contacts, overlaps, routes, nodes):
    gaps = {}
    for contact in contacts:
        if contact["type"] != "crossing" or contact["connections"] in overlaps:
            continue
        key, other_key = contact["connections"]
        index, point = contact["first_segment"], contact["point"]
        a, b = routes[key][index:index+2]
        other_index = contact["second_segment"]
        c, d = routes[other_key][other_index:other_index+2]
        if min(math.dist(end, point) for end in (a, b, c, d)) < 14:
            continue
        if any(other is not contact and math.dist(point, other["point"]) < 22 for other in contacts):
            continue
        length = math.dist(a, b)
        if abs(cross(subtract(b, a), subtract(d, c))) < 0.5*length*math.dist(c, d):
            continue
        distance = math.dist(a, point)
        start = advance(a, subtract(b, a), (distance-7)/length)
        stop = advance(a, subtract(b, a), (distance+7)/length)
        if any(crosses_box(start, stop, node) for node in nodes.values()):
            continue
        gaps.setdefault(key, {}).setdefault(index, []).append((distance, start, stop))
        contact["gapped_connection"] = key
    return gaps


def visible_strokes(route, gaps):
    parts = []
    current = [route[0]]
    for index, stop in enumerate(route[1:]):
        for _, gap_start, gap_end in sorted(gaps.get(index, [])):
            parts.append([*current, gap_start])
            current = [gap_end]
        current.append(stop)
    return [*parts, current]


def prepare_routes(spec, nodes, edges, warnings):
    width, height = spec["canvas"]
    routes = {}
    degree = {}
    for key, item in edges.items():
        kind = item["kind"]
        require(kind in FLOWS, f"{key}: unknown line kind {kind}")
        direction = item.get("direction")
        require(direction in {"forward", "both", "none"}, f"{key}: declare direction")
        if kind in {"assembly", "uncertain"}:
            require(direction == "none", f"{key}: {kind} does not assert flow direction")
        if kind in {"sequence", "dependency"}:
            require(direction in {"forward", "none"}, f"{key}: represent each workflow transition separately")
        for point in item.get("via", []):
            require(vector(point, 2), f"{key}: invalid waypoint")
        a, a_port = endpoint_node(item["from"])
        b, b_port = endpoint_node(item["to"])
        require(a in nodes and b in nodes, f"{key}: unknown source or target")
        if a == b:
            require(len(item.get("via", [])) >= 2, f"{key}: self loop needs explicit waypoints")
        via = item.get("via", [])
        start, sn = endpoint(nodes[a], a_port, via[0] if via else nodes[b]["at"], item, "out")
        stop, en = endpoint(nodes[b], b_port, via[-1] if via else nodes[a]["at"], item, "in")
        route = [start, *map(tuple, via), stop] if via else auto_route(start, stop, sn, en)
        route = [point for i, point in enumerate(route) if i == 0 or point != route[i-1]]
        require(len(route) >= 2, f"{key}: coincident ports")
        require(all(0 <= x <= width and 0 <= y <= height for x, y in route),
                f"{key}: route passes outside the canvas")
        if not (segment_enters_port(route[0], route[1], sn)
                and segment_enters_port(route[-1], route[-2], en)):
            warnings.append(f"{key}: a route does not meet its specified port side")
        for node_id, node in nodes.items():
            if node_id not in {a, b} and any(crosses_box(s, t, node) for s, t in zip(route, route[1:])):
                warnings.append(f"{key}: route crosses unrelated component {node_id}")
        if kind in {"sequence", "dependency"}:
            degree.setdefault(a, []).append(item)
            old, new = nodes[a].get("step"), nodes[b].get("step")
            if kind == "sequence" and type(old) is int and type(new) is int and new <= old and not item.get("recycle"):
                warnings.append(f"{key}: non-increasing step numbers, check order or document the loop")
        if "label_at" in item:
            require(vector(item["label_at"], 2), f"{key}: invalid label position")
        routes[key] = route
    for start, transitions in degree.items():
        if nodes[start]["kind"] == "decision" and len(transitions) > 1:
            for edge in transitions:
                if not (edge.get("condition") or edge.get("label")):
                    warnings.append(f"{edge['id']}: decision branch has no visible condition")
    return routes


def svg(parent, local, content=None, **attrs):
    obj = ET.SubElement(parent, f"{{{SVG}}}{local}", {
        key.replace("_", "-"): str(value) for key, value in attrs.items() if value is not None
    })
    obj.text = content
    return obj


def layer(root, label, key):
    group = svg(root, "g", id=f"layer-{key}")
    group.set(f"{{{INK}}}groupmode", "layer")
    group.set(f"{{{INK}}}label", label)
    return group


def link(parent, prefix, item):
    group = svg(parent, "g", id=f"{prefix}-{item['id']}",
                data_evidence=" ".join(item.get("evidence", [])))
    for field, locator in item.get("_cell", {}).items():
        group.set("data-source-"+field.replace("_", "-"), locator)
    if item.get("uncertainty"):
        svg(group, "desc", item["uncertainty"])
    return group


def label(parent, x, y, content, size=16, fill="#172c41", **attrs):
    return svg(parent, "text", str(content), x=x, y=y, font_size=size, fill=fill,
               font_family=FONT, **attrs)


def size_text(content, size):
    return sum(1.0 if unicodedata.east_asian_width(c) in {"W", "F"}
               else 0.36 if c in " ,:ilI" else 0.61 for c in str(content))*size


def points_attr(points):
    return " ".join(f"{x:g},{y:g}" for x, y in points)


def arrow(parent, a, b, color, weight):
    dx, dy = b[0]-a[0], b[1]-a[1]
    total = math.hypot(dx, dy)
    size = min(total*0.88, max(11, weight*4))
    ux, uy = dx/total, dy/total
    half = 0.43*size
    x, y = b[0]-ux*size, b[1]-uy*size
    svg(parent, "polygon", points=points_attr([b, (x-uy*half, y+ux*half),
                                             (x+uy*half, y-ux*half)]), fill=color)


def dashed_path(route, pattern):
    # Use editable path segments so the stroke survives renderers that drop dasharray.
    lengths = [float(value) for value in pattern.split()]
    phase, remaining = 0, lengths[0]
    commands = []
    drawing = False
    for a, b in zip(route, route[1:]):
        total = math.dist(a, b)
        if total == 0:
            continue
        unit = ((b[0]-a[0])/total, (b[1]-a[1])/total)
        position = 0.0
        while total-position > 1e-8:
            end = position + min(remaining, total-position)
            if phase % 2 == 0:
                if not drawing:
                    commands.append("M" + points_attr([advance(a, unit, position)]))
                commands.append("L" + points_attr([advance(a, unit, end)]))
                drawing = True
            remaining -= end-position
            position = end
            if remaining <= 1e-8:
                phase = (phase+1) % len(lengths)
                remaining = lengths[phase]
                drawing = False
    return " ".join(commands)


def draw_flow(parent, route, color, dash, weight, direction, strokes=None):
    style = {"fill": "none", "stroke": color, "stroke_width": weight,
             "stroke_linecap": "round", "stroke_linejoin": "round"}
    for body in strokes if strokes is not None else [route]:
        if dash:
            svg(parent, "path", d=dashed_path(body, dash), data_dash_pattern=dash, **style)
        else:
            svg(parent, "polyline", points=points_attr(body), **style)
    if direction in {"forward", "both"}:
        arrow(parent, route[-2], route[-1], color, weight)
    if direction == "both":
        arrow(parent, route[1], route[0], color, weight)


def junction_label(item, routes, canvas, warnings):
    x, y = item["at"]
    radius = min(item["size"])/2
    extent = size_text(item["label"], 12)+8
    candidates = [(x, y+radius+13), (x, y-radius-5),
                  (x+radius+extent/2+7, y+4), (x-radius-extent/2-7, y+4)]
    width, height = canvas
    for px, py in candidates:
        box = {"at": (px, py-4), "size": (extent, 18)}
        if (extent/2 <= px <= width-extent/2 and 14 <= py <= height-6
                and not any(crosses_box(a, b, box) for route in routes
                            for a, b in zip(route, route[1:]))):
            return px, py
    warnings.append(f"{item['id']}: the junction label may touch a line; allow more space")
    return candidates[0]


def equipment_symbol(parent, item, x, y, color):
    """Editable, non-scale category marks. No assumptions about internal construction."""
    kind = item["kind"]
    g = svg(parent, "g", id="symbol-"+item["id"], transform=f"translate({x:g} {y:g})",
            fill="none", stroke=color, stroke_width=2, stroke_linejoin="round",
            stroke_linecap="round", data_kind=kind)
    if kind == "pump":
        svg(g,"circle",cx=0,cy=0,r=13)
        svg(g,"path",d="M-7 -9 L10 0 L-7 9 Z",fill=color)
        svg(g,"path",d="M-20 0H-13 M13 0H20")
    elif kind == "reservoir":
        svg(g,"ellipse",cx=0,cy=-10,rx=13,ry=4)
        svg(g,"path",d="M-13 -10V9 C-13 15 13 15 13 9V-10 M-13 0 C-13 6 13 6 13 0")
    elif kind == "vessel":
        svg(g,"rect",x=-15,y=-12,width=30,height=24,rx=4)
        svg(g,"path",d="M-21 0H-15 M15 0H21")
        svg(g,"circle",cx=0,cy=0,r=7)
    elif kind == "sink":
        svg(g,"path",d="M-20 -4 L-15 10 H15 L20 -4 M-12 5 H12")
    elif kind == "sensor":
        svg(g,"rect",x=-17,y=-13,width=34,height=23,rx=3)
        svg(g,"path",d="M-12 -1 H-7 L-4 -7 L1 5 L6 -1 H12 M0 10V14 M-7 14 H7")
    elif kind == "valve":
        svg(g,"path",d="M-15 -8 L15 8 V-8 L-15 8 Z M0 0 V-13 M-7 -13 H7")
    else:
        raise ValueError("Unsupported symbol")


def geometry(group, item, warnings, routes, canvas, symbols=False):
    x, y = item["at"]
    w, h = item["size"]
    kind = item["kind"]
    fill, border, radius = SYMBOLS[kind]
    group.set("data-kind", kind)
    if kind == "junction":
        svg(group, "circle", cx=x, cy=y, r=min(w, h)/2, fill=border)
        px, py = junction_label(item, routes, canvas, warnings)
        label(group, px, py, item["label"], 12, text_anchor="middle")
        return
    dash = "4 4" if item.get("uncertainty") else None
    if kind == "decision":
        svg(group, "polygon", points=points_attr([
            (x-w/2, y), (x, y-h/2), (x+w/2, y), (x, y+h/2), (x-w/2, y),
        ]), fill=fill, stroke=border, stroke_width=1.7, stroke_dasharray=dash)
    else:
        svg(group, "rect", x=x-w/2, y=y-h/2, width=w, height=h, rx=radius,
            fill=fill, stroke=border, stroke_width=1.7, stroke_dasharray=dash)
    lines = item["label"].split("\n")
    meaningful_width = w*0.55 if kind == "decision" else w-18
    if len(lines)*18 > h-13 or max(size_text(line, 15) for line in lines) > meaningful_width:
        warnings.append(f"{item['id']}: label may exceed its component")
    vertical = -6 if item.get("detail") else 0
    if (item.get("symbol", symbols) and kind in {"pump","reservoir","vessel","sink","sensor","valve"}
            and "step" not in item and not item.get("detail") and len(lines)==1
            and h >= 72 and w >= 84 and not any(p.get("label") for p in item.get("ports", []))):
        equipment_symbol(group, item, x, y-11, border)
        vertical = 17
    if kind == "decision" and "step" in item:
        vertical += 7
    for i, text in enumerate(lines):
        label(group, x, y+5+vertical+(i-(len(lines)-1)/2)*18, text, 15,
              text_anchor="middle", font_weight=700)
    if item.get("detail"):
        label(group, x, y+h/2-12, item["detail"], 11, "#445d73", text_anchor="middle")
    if "step" in item:
        bx, by, radius = x-w/2+12, y-h/2+12, 12
        if kind == "decision":
            bx, by, radius = x, y-h/2+16, 9
        svg(group, "circle", cx=bx, cy=by, r=radius, fill=border)
        label(group, bx, by+3.5, item["step"], 10, "#ffffff", text_anchor="middle", font_weight=700)


def render(spec, target):
    sources, frames, nodes, edges = project(spec)
    width, height = spec["canvas"]
    warnings = []
    routes = prepare_routes(spec, nodes, edges, warnings)
    centerlines = {key: stroke_route(route) for key, route in routes.items()}
    contacts, overlaps = connection_contacts(centerlines, edges)
    gaps = crossing_gaps(contacts, overlaps, centerlines, nodes)
    crossovers = [list(pair) for pair in dict.fromkeys(tuple(c["connections"]) for c in contacts)]
    for first, second in overlaps:
        warnings.append(f"{first} / {second}: overlapping strokes; separate the routes with via")
    for contact in contacts:
        if contact["type"] == "touch":
            first, second = contact["connections"]
            warnings.append(f"{first} / {second}: touch without a shared endpoint; check via or junction")
    root = ET.Element(f"{{{SVG}}}svg", {"width": str(width), "height": str(height),
                      "viewBox": f"0 0 {width} {height}", "role": "img",
                      "aria-labelledby": "document-title"})
    svg(root, "title", spec["title"], id="document-title")
    svg(root, "metadata", f"experimental-setup-roadmap {VERSION}")
    background = layer(root, "Canvas and regions", "regions")
    svg(background, "rect", x=0, y=0, width=width, height=height, fill="#ffffff")
    for f in frames.values():
        x, y, w, h = f["box"]
        group = link(background, "frame", f)
        svg(group, "rect", x=x, y=y, width=w, height=h, rx=10, fill=f.get("fill", "#f1f5f8"),
            stroke="#b5c4d0", stroke_width=1)
        label(group, x+15, y+23, f["label"], 14, "#344f68", font_weight=700)
    flow = layer(root, "Connections and dependencies", "connections")
    for key, edge in edges.items():
        group = link(flow, "connection", edge)
        _, color, dash, weight = FLOWS[edge["kind"]]
        group.set("data-kind", edge["kind"])
        group.set("data-source", edge["from"] if isinstance(edge["from"], str) else "/".join(edge["from"]))
        group.set("data-target", edge["to"] if isinstance(edge["to"], str) else "/".join(edge["to"]))
        group.set("data-direction", edge["direction"])
        strokes = visible_strokes(centerlines[key], gaps[key]) if key in gaps else None
        draw_flow(group, routes[key], color, dash, weight, edge["direction"], strokes)
    parts = layer(root, "Editable components", "components")
    ports = layer(root, "Ports and interfaces", "ports")
    for key, item in nodes.items():
        x, y = item["at"]
        w, h = item["size"]
        if item.get("frame"):
            fx, fy, fw, fh = frames[item["frame"]]["box"]
            if x-w/2 < fx or x+w/2 > fx+fw or y-h/2 < fy or y+h/2 > fy+fh:
                warnings.append(f"{key}: component is partly outside its declared region")
        for other in nodes.values():
            if other["id"] <= key:
                continue
            tx, ty = other["at"]
            tw, th = other["size"]
            if abs(tx-x) < (w+tw)/2 and abs(ty-y) < (h+th)/2:
                warnings.append(f"{key} / {other['id']}: overlapping component boxes")
        geometry(link(parts, "component", item), item, warnings, routes.values(), (width, height),
                 spec["mode"] == "apparatus" and spec.get("symbols", False))
        for port in item.get("ports", []):
            pxpy, normal = point_for_port(item, port["side"], port.get("offset", 0.5))
            px, py = pxpy
            refs = port.get("evidence", item.get("evidence", []))
            group = svg(ports, "g", id=f"port-{key}--{port['id']}",
                        data_evidence=" ".join(refs), data_role=port.get("role", "both"))
            svg(group, "circle", cx=px, cy=py, r=3.6, fill="#ffffff", stroke="#465970", stroke_width=1.1)
            if port.get("label"):
                dx, dy = normal
                anchor = "end" if dx == 1 else "start" if dx == -1 else "middle"
                label(group, px-dx*8, py-dy*10+3, port["label"], 10, text_anchor=anchor)
    text_layer = layer(root, "Labels and key", "text")
    label(text_layer, 30, 45, spec["title"], 29, font_weight=700)
    if spec.get("subtitle"):
        label(text_layer, 30, 70, spec["subtitle"], 14, "#4a6379")
    for key, edge in edges.items():
        caption, condition = edge.get("label"), edge.get("condition")
        if condition and condition != caption:
            caption = f"{caption} ({condition})" if caption else condition
        if edge.get("uncertainty"):
            caption = f"? {caption}" if caption else "?"
        if not caption:
            continue
        route = routes[key]
        a, b = max(zip(route, route[1:]), key=lambda pair: math.dist(*pair))
        px, py = edge.get("label_at", [(a[0]+b[0])/2, (a[1]+b[1])/2-10])
        span = size_text(caption, 13)+12
        if px-span/2 < 0 or px+span/2 > width or py < 14 or py > height-7:
            warnings.append(f"{key}: connection label may be clipped")
        for node in nodes.values():
            nx, ny = node["at"]
            nw, nh = node["size"]
            if (abs(px-nx) < (span+nw)/2 and
                    py+5 > ny-nh/2 and py-13 < ny+nh/2):
                warnings.append(f"{key}: connection label may mask component {node['id']}")
        group = link(text_layer, "connection-label", edge)
        svg(group, "rect", x=px-span/2, y=py-13, width=span, height=18, rx=4, fill="#ffffff")
        label(group, px, py, caption, 13, FLOWS[edge["kind"]][1], text_anchor="middle")
    used = {(edge["kind"], edge["direction"]) for edge in edges.values()}
    if spec.get("legend", True) and used:
        x0, y = spec.get("legend_at", [30, height-70])
        x = x0
        label(text_layer, x, y, spec.get("legend_title", "Connection key"), 14, font_weight=700)
        y += 23
        for kind, (name, color, dash, weight) in FLOWS.items():
            for key, direction in sorted(used):
                if key != kind:
                    continue
                caption = spec.get("flow_labels", {}).get(kind, name)
                if direction == "both":
                    caption += " (two-way)"
                elif direction == "none" and kind not in {"assembly", "uncertain"}:
                    caption += " (direction unspecified)"
                extent = size_text(caption, 12)+64
                if x+extent > width-30 and x > x0:
                    x, y = x0, y+23
                draw_flow(text_layer, [(x, y-4), (x+32, y-4)], color, dash, weight, direction)
                label(text_layer, x+42, y, caption, 12)
                x += extent
        if any(node["kind"] == "junction" for node in nodes.values()):
            caption = "Connected junction"
            if x+64+size_text(caption, 12) > width-30 and x > x0:
                x, y = x0, y+23
            svg(text_layer, "circle", cx=x+16, cy=y-4, r=4.5, fill=SYMBOLS["junction"][1],
                id="junction-key")
            label(text_layer, x+42, y, caption, 12)
        if crossovers:
            y += 22
            note = ("A line gap marks an unconnected crossing." if gaps
                    and all(c.get("gapped_connection") for c in contacts)
                    else "Only documented junctions connect crossing lines.")
            label(text_layer, x0, y, spec.get("crossing_note", note),
                  11, "#4a6379", id="crossing-note")
        if y > height-10:
            warnings.append("Connection key exceeds the bottom margin")
    target.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)
    return {
        "generator": f"roadmap.py {VERSION}", "input_id": spec.get("input_id"), "mode": spec["mode"],
        "canvas_css_pixels": spec["canvas"], "editable_svg": str(target), "sources": list(sources.values()),
        "frames": [{"svg_id": f"frame-{f['id']}", **f} for f in frames.values()],
        "components": [{"svg_id": f"component-{v['id']}", **v} for v in nodes.values()],
        "connections": [{"svg_id": f"connection-{v['id']}", **v, "rendered_route": routes[v["id"]]}
                        for v in edges.values()],
        "crossing_pairs_without_implicit_connections": crossovers,
        "route_contacts": contacts, "overlapping_route_pairs": overlaps, "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("svg", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--export", action="store_true", help="Export PDF and PNG from the same SVG")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--width-px", type=int)
    args = parser.parse_args()
    if len({value.resolve() for value in (args.input, args.svg, args.report)}) != 3:
        parser.error("Use distinct input, SVG and report paths")
    try:
        spec = json.loads(args.input.read_text(encoding="utf-8-sig"))
        outputs = [args.svg, args.report]
        if args.export:
            outputs.extend(args.svg.with_suffix(ext) for ext in (".png", ".pdf"))
        reserved = {p.resolve() for p in outputs}
        if len(reserved) != len(outputs) or args.input.resolve() in reserved:
            raise ValueError("Use distinct input and artifact paths")
        origin = resolve(spec, args.input, reserved)
        result = render(spec, args.svg)
        result["source_checks"] = origin
        result["svg_sha256"] = digest(args.svg)
        result["warnings"].extend(origin["warnings"])
        if args.export:
            from artifact import render_svg
            export = render_svg(args.svg, args.svg, args.dpi, args.width_px, "auto", [])
            result["export"] = export
            result["warnings"].extend(export.get("warnings", []))
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        for problem in result["warnings"]:
            print(f"warning: {problem}", file=sys.stderr)
    except (KeyError, TypeError, ValueError, AttributeError, OSError) as error:
        parser.exit(1, f"roadmap: {error}\n")


if __name__ == "__main__":
    main()
