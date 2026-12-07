"""Build board.excalidraw and board.svg from board.yaml.

Both outputs come from one layout, so they always agree. No renderer is needed:
the SVG is written directly. Run: uv run python 01-domain-model/eventstorming/build_board.py
"""
import json
import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import yaml

HERE = Path(__file__).parent
SRC = HERE / "board.yaml"
REPORT = HERE.parent / "profiling" / "report.md"

# type -> (fill, stroke, legend label)
STYLE = {
    "event": ("#FFC078", "#E8590C", "Domain event"),
    "hotspot": ("#FFA8C5", "#C2255C", "Hotspot"),
    "policy": ("#D0BFFF", "#6741D9", "Policy"),
    "external": ("#DEE2E6", "#495057", "External system"),
}
INK = "#1E1E1E"
MUTED = "#5C636A"
LANE_FILL = ("#F8F9FA", "#FFFFFF")
FONT = "Segoe UI, Helvetica, Arial, sans-serif"

W, H = 128, 88            # sticky size
GAP = 26                  # horizontal gap between columns
PITCH = W + GAP
ROWP = H + 14             # vertical pitch between sticky rows
LANE_PAD = 14
MARGIN = 24
LABEL_W = 190
HEADER = 164
LEGEND_COL_W = 780
FS, LH = 13, 16           # sticky font size and line height
TAG_H = 18                # space reserved at the bottom of a sticky for the evidence tag
WRAP = 15


def load() -> dict:
    data = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    report_ids = set(re.findall(r"^## (P\d+)\b", REPORT.read_text(encoding="utf-8"), re.M))
    seen = {}
    for lane in data["lanes"]:
        for it in lane["items"]:
            if it["id"] in seen:
                raise ValueError(f"duplicate id {it['id']}")
            extra = set(it) - {"id", "type", "text", "col", "near", "evidence", "direction"}
            if extra or not {"id", "type", "text"} <= set(it):
                raise ValueError(f"{it.get('id', it)}: bad keys {sorted(extra)} (quote text that contains a comma)")
            if it["type"] not in STYLE:
                raise ValueError(f"{it['id']}: unknown type {it['type']}")
            if "evidence" in it and it["evidence"] not in report_ids:
                raise ValueError(f"{it['id']}: evidence {it['evidence']} is not a check in report.md")
            seen[it["id"]] = it
    legend = data.get("legend", {})
    if set(legend) != set(STYLE):
        raise ValueError(f"legend needs exactly these keys: {sorted(STYLE)}")
    for kind, text in legend.items():
        if (len(STYLE[kind][2]) + 2 + len(text)) * 6.4 > LEGEND_COL_W - 60:
            raise ValueError(f"legend text for {kind} is too long for its cell")
    return data


def legend_cells(data: dict):
    """Yield (kind, x, y) for the 2x2 legend grid, y being the top of the swatch."""
    for i, kind in enumerate(STYLE):
        yield kind, MARGIN + (i % 2) * LEGEND_COL_W, MARGIN + 62 + (i // 2) * 26


def layout(data: dict) -> dict:
    """Assign col, row and pixel boxes to every item; return items by id plus lane boxes."""
    items, lanes = {}, []
    for li, lane in enumerate(data["lanes"]):
        cols = {}  # col -> next free row
        for it in lane["items"]:
            it["lane"] = li
            if "near" in it:
                ref = items.get(it["near"])
                if ref is None or ref["lane"] != li:
                    raise ValueError(f"{it['id']}: near must name an earlier item in the same lane")
                it["col"] = it.get("col", ref["col"])
                if it["type"] not in ("external", "hotspot"):
                    raise ValueError(f"{it['id']}: only externals and hotspots may use near")
                if it["type"] == "external" and cols.get(it["col"], 1) != 1:
                    raise ValueError(f"{it['id']}: list externals before hotspots in the lane")
                it["row"] = cols.get(it["col"], 1)
                cols[it["col"]] = it["row"] + 1
            else:
                if it["type"] in ("external", "hotspot"):
                    raise ValueError(f"{it['id']}: externals and hotspots need near")
                it["row"] = 0
                if any(o["col"] == it["col"] and o["row"] == 0 and o["lane"] == li for o in items.values()):
                    raise ValueError(f"{it['id']}: column {it['col']} already used on the timeline row")
            items[it["id"]] = it
        rows = 1 + max([it["row"] for it in lane["items"]] + [0])
        lanes.append({"name": lane["name"], "rows": rows, "items": lane["items"]})

    y = MARGIN + HEADER
    gx = MARGIN + LABEL_W + 16
    ncols = 1 + max(it["col"] for it in items.values())
    width = gx + ncols * PITCH - GAP + MARGIN + 8
    for ln in lanes:
        ln["y"] = y
        ln["h"] = 2 * LANE_PAD + ln["rows"] * ROWP - 14
        y += ln["h"]
        for it in ln["items"]:
            it["x"] = gx + it["col"] * PITCH
            it["y"] = ln["y"] + LANE_PAD + it["row"] * ROWP
    return {"items": items, "lanes": lanes, "width": width, "height": y + MARGIN, "gx": gx}


def lines_for(it: dict) -> list[str]:
    lines = textwrap.wrap(it["text"], WRAP, break_long_words=False)
    if len(lines) > 4 or any(len(s) > WRAP + 2 for s in lines):
        raise ValueError(f"{it['id']}: text does not fit a sticky: {lines}")
    return lines


def flow_points(a: dict, b: dict, items: dict) -> list[tuple[float, float]]:
    """Polyline for a flow arrow, from a's right edge to b's left edge."""
    if b["col"] != a["col"] + 1:
        raise ValueError(f"flow {a['id']} -> {b['id']}: target must be one column to the right")
    sx, sy = a["x"] + W, a["y"] + H / 2
    ex, ey = b["x"], b["y"] + H / 2
    if a["lane"] == b["lane"]:
        return [(sx, sy), (ex, ey)]
    if b["lane"] < a["lane"]:
        raise ValueError(f"flow {a['id']} -> {b['id']}: flows run down the lanes")
    mx = sx + GAP / 2
    return [(sx, sy), (mx, sy), (mx, ey), (ex, ey)]


def link_points(it: dict, items: dict) -> list[tuple[float, float]]:
    """Dotted link between an external and the event it sits under (row 1, same column)."""
    ev = next(o for o in items.values() if o["lane"] == it["lane"] and o["col"] == it["col"] and o["row"] == 0)
    cx = it["x"] + W / 2
    top, bottom = ev["y"] + H, it["y"]
    return [(cx, top), (cx, bottom)] if it["direction"] == "out" else [(cx, bottom), (cx, top)]


# ---------------------------------------------------------------- SVG

def svg(data: dict, lay: dict) -> str:
    items, lanes = lay["items"], lay["lanes"]
    w, h = lay["width"], lay["height"]
    o = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}">',
        f"<title>{escape(data['title'])}</title>",
        '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>',
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>',
        f'<text x="{MARGIN}" y="{MARGIN + 22}" font-size="22" font-weight="700" fill="{INK}">{escape(data["title"])}</text>',
        f'<text x="{MARGIN}" y="{MARGIN + 44}" font-size="13" fill="{MUTED}">{escape(data["subtitle"])}</text>',
    ]
    # legend
    for kind, lx, ly in legend_cells(data):
        fill, stroke, label = STYLE[kind]
        o.append(f'<rect x="{lx}" y="{ly}" width="22" height="16" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        o.append(f'<text x="{lx + 30}" y="{ly + 13}" font-size="12" fill="{INK}"><tspan font-weight="700">{label}:</tspan> {escape(data["legend"][kind])}</text>')
    # time arrow
    ty = MARGIN + HEADER - 14
    o.append(f'<line x1="{lay["gx"]}" y1="{ty}" x2="{w - MARGIN}" y2="{ty}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#arr)"/>')
    o.append(f'<text x="{lay["gx"]}" y="{ty - 6}" font-size="12" fill="{MUTED}">Time</text>')

    for i, ln in enumerate(lanes):
        o.append(f'<rect x="{MARGIN}" y="{ln["y"]}" width="{w - 2 * MARGIN}" height="{ln["h"]}" fill="{LANE_FILL[i % 2]}" stroke="#CED4DA"/>')
        o.append(f'<line x1="{MARGIN + LABEL_W}" y1="{ln["y"]}" x2="{MARGIN + LABEL_W}" y2="{ln["y"] + ln["h"]}" stroke="#CED4DA"/>')
        o.append(f'<text x="{MARGIN + 14}" y="{ln["y"] + ln["h"] / 2 + 5}" font-size="14" font-weight="600" fill="{INK}">{escape(ln["name"])}</text>')

    # arrows first so stickies sit on top
    for a_id, b_id in data["flows"]:
        pts = " ".join(f"{x},{y}" for x, y in flow_points(items[a_id], items[b_id], items))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="1.5" marker-end="url(#arr)"/>')
    for it in items.values():
        if it["type"] == "external":
            pts = " ".join(f"{x},{y}" for x, y in link_points(it, items))
            o.append(f'<polyline points="{pts}" fill="none" stroke="{STYLE["external"][1]}" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#arr)"/>')

    for it in items.values():
        fill, stroke, _ = STYLE[it["type"]]
        x, y = it["x"], it["y"]
        o.append(f'<g id="{it["id"]}"><rect x="{x}" y="{y}" width="{W}" height="{H}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        ls = lines_for(it)
        top = y + (H - TAG_H - len(ls) * LH) / 2
        for k, s in enumerate(ls):
            o.append(f'<text x="{x + W / 2}" y="{top + LH * k + 12}" font-size="{FS}" text-anchor="middle" fill="{INK}">{escape(s)}</text>')
        if "evidence" in it:
            o.append(f'<text x="{x + W - 6}" y="{y + H - 6}" font-size="11" font-weight="700" text-anchor="end" fill="{stroke}">{it["evidence"]}</text>')
        o.append("</g>")
    o.append("</svg>")
    return "\n".join(o) + "\n"


# ---------------------------------------------------------------- Excalidraw

class Ex:
    def __init__(self) -> None:
        self.els: list[dict] = []
        self.n = 0

    def base(self, kind: str, x: float, y: float, w: float, h: float, **kw) -> dict:
        self.n += 1
        el = {
            "id": kw.pop("id", f"el{self.n}"), "type": kind, "x": x, "y": y, "width": w, "height": h,
            "angle": 0, "strokeColor": INK, "backgroundColor": "transparent", "fillStyle": "solid",
            "strokeWidth": 1, "strokeStyle": "solid", "roughness": 0, "opacity": 100, "groupIds": [],
            "frameId": None, "roundness": None, "seed": self.n * 7919, "version": 1,
            "versionNonce": self.n * 104729, "isDeleted": False, "boundElements": [], "updated": 1,
            "link": None, "locked": False,
        }
        el.update(kw)
        self.els.append(el)
        return el

    def text(self, s: str, x: float, y: float, size: int, **kw) -> dict:
        ls = s.split("\n")
        w = max(len(t) for t in ls) * size * 0.55
        h = len(ls) * size * 1.25
        return self.base(
            "text", x, y, w, h, text=s, originalText=s, fontSize=size, fontFamily=2, textAlign=kw.pop("align", "left"),
            verticalAlign="top", baseline=int(size), containerId=kw.pop("container", None), lineHeight=1.25,
            autoResize=True, **kw,
        )


def excalidraw(data: dict, lay: dict) -> dict:
    items, lanes = lay["items"], lay["lanes"]
    ex = Ex()
    w = lay["width"]
    ex.text(data["title"], MARGIN, MARGIN, 22, strokeColor=INK)
    ex.text(data["subtitle"], MARGIN, MARGIN + 32, 13, strokeColor=MUTED)
    for kind, lx, ly in legend_cells(data):
        fill, stroke, label = STYLE[kind]
        ex.base("rectangle", lx, ly, 22, 16, strokeColor=stroke, backgroundColor=fill, strokeWidth=2, roundness={"type": 3})
        ex.text(f"{label}: {data['legend'][kind]}", lx + 30, ly, 12)
    ty = MARGIN + HEADER - 14
    ex.base("arrow", lay["gx"], ty, w - MARGIN - lay["gx"], 0, strokeColor=MUTED, strokeWidth=2,
            points=[[0, 0], [w - MARGIN - lay["gx"], 0]], startBinding=None, endBinding=None,
            startArrowhead=None, endArrowhead="arrow", lastCommittedPoint=None)
    ex.text("Time", lay["gx"], ty - 20, 12, strokeColor=MUTED)

    for i, ln in enumerate(lanes):
        ex.base("rectangle", MARGIN, ln["y"], w - 2 * MARGIN, ln["h"], strokeColor="#CED4DA", backgroundColor=LANE_FILL[i % 2], locked=True)
        ex.text(ln["name"], MARGIN + 14, ln["y"] + ln["h"] / 2 - 9, 14, strokeColor=INK)

    ids = {}
    for it in items.values():
        fill, stroke, _ = STYLE[it["type"]]
        gid = f"grp_{it['id']}"
        rect = ex.base("rectangle", it["x"], it["y"], W, H, id=f"n_{it['id']}", strokeColor=stroke, backgroundColor=fill,
                       strokeWidth=2, roundness={"type": 3}, groupIds=[gid])
        ls = lines_for(it)
        body = "\n".join(ls)
        tx = ex.text(body, 0, 0, FS, container=rect["id"], groupIds=[gid], align="center")
        tx["verticalAlign"] = "middle"
        tx["x"] = it["x"] + (W - tx["width"]) / 2
        tx["y"] = it["y"] + (H - TAG_H - tx["height"]) / 2
        rect["boundElements"].append({"type": "text", "id": tx["id"]})
        ids[it["id"]] = rect
        if "evidence" in it:
            ex.text(it["evidence"], it["x"] + W - 6 - 22, it["y"] + H - 17, 11, strokeColor=stroke, groupIds=[gid], align="right")

    def arrow(pts, src, dst, dashed=False, color=INK):
        x0, y0 = pts[0]
        rel = [[x - x0, y - y0] for x, y in pts]
        a = ex.base("arrow", x0, y0, max(abs(p[0]) for p in rel), max(abs(p[1]) for p in rel), strokeColor=color, strokeWidth=2,
                    strokeStyle="dashed" if dashed else "solid", points=rel,
                    startBinding={"elementId": src["id"], "focus": 0, "gap": 1},
                    endBinding={"elementId": dst["id"], "focus": 0, "gap": 1},
                    startArrowhead=None, endArrowhead="arrow", lastCommittedPoint=None)
        src["boundElements"].append({"type": "arrow", "id": a["id"]})
        dst["boundElements"].append({"type": "arrow", "id": a["id"]})

    for a_id, b_id in data["flows"]:
        arrow(flow_points(items[a_id], items[b_id], items), ids[a_id], ids[b_id])
    for it in items.values():
        if it["type"] == "external":
            ev = next(o for o in items.values() if o["lane"] == it["lane"] and o["col"] == it["col"] and o["row"] == 0)
            src, dst = (ids[ev["id"]], ids[it["id"]]) if it["direction"] == "out" else (ids[it["id"]], ids[ev["id"]])
            arrow(link_points(it, items), src, dst, dashed=True, color=STYLE["external"][1])

    return {"type": "excalidraw", "version": 2, "source": "build_board.py", "elements": ex.els,
            "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}


def main() -> None:
    data = load()
    lay = layout(data)
    (HERE / "board.svg").write_text(svg(data, lay), encoding="utf-8", newline="\n")
    (HERE / "board.excalidraw").write_text(json.dumps(excalidraw(data, lay), indent=2) + "\n", encoding="utf-8", newline="\n")
    n = len(lay["items"])
    print(f"board: {len(lay['lanes'])} lanes, {n} items, {len(data['flows'])} flows, {lay['width']}x{lay['height']} px")


main()
