"""Render the project's Mermaid and PlantUML diagrams with matplotlib.

Every node, edge, label, entity, relationship, message and task is parsed from the
diagram source in the approved documentation (pre_development/ and dataset/documentation/),
so a rendered figure cannot contain a relationship that the source does not. Only the
*positions* of boxes are chosen here (automatic layered layout, or a fixed grid for the
diagrams with groups). Rendering is fully local (no online renderer).

Usage:  python diagrams.py [--only NAME]
Output: deliverables/academic_submission/12_supporting_materials/diagrams/<name>.{png,svg,pdf}
        plus the original source as <name>.mmd / <name>.puml and diagram_manifest.json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patches  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "deliverables" / "academic_submission" / "12_supporting_materials" / "diagrams"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Segoe UI Symbol", "DejaVu Sans"]
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["pdf.fonttype"] = 42

# --------------------------------------------------------------------------------------
# Registry: source file, block index (1-based, counting mermaid+plantuml fences), name
# --------------------------------------------------------------------------------------
REGISTRY = [
    ("pre_development/01_project_initiation/STAKEHOLDER_ANALYSIS.md", 1, "stakeholder_power_interest_grid"),
    ("pre_development/02_research/CONCEPTUAL_FRAMEWORK.md", 1, "conceptual_framework"),
    ("pre_development/03_feasibility/PROJECT_TIMELINE.md", 1, "project_gantt_chart"),
    ("pre_development/05_system_analysis/SYSTEM_ANALYSIS.md", 1, "as_is_process"),
    ("pre_development/05_system_analysis/SYSTEM_ANALYSIS.md", 2, "functional_decomposition"),
    ("pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md", 1, "activity_validation_and_cleaning"),
    ("pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md", 2, "activity_model_training"),
    ("pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md", 3, "state_dataset_version"),
    ("pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md", 4, "state_model"),
    ("pre_development/05_system_analysis/SYSTEM_WORKFLOW.md", 1, "system_workflow"),
    ("pre_development/05_system_analysis/SYSTEM_WORKFLOW.md", 2, "workflow_sequence_overview"),
    ("pre_development/06_system_design/ARCHITECTURE_DIAGRAMS.md", 1, "system_architecture"),
    ("pre_development/06_system_design/ARCHITECTURE_DIAGRAMS.md", 2, "module_dependency_rules"),
    ("pre_development/06_system_design/DATA_FLOW_DIAGRAMS.md", 1, "dfd_context_level0"),
    ("pre_development/06_system_design/DATA_FLOW_DIAGRAMS.md", 2, "dfd_level1"),
    ("pre_development/06_system_design/DATABASE_DESIGN.md", 1, "entity_relationship_diagram"),
    ("pre_development/06_system_design/SYSTEM_ARCHITECTURE.md", 1, "deployment_view"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 1, "uml_use_case"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 2, "use_case_mermaid_approximation"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 3, "uml_activity"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 4, "sequence_upload_and_validate"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 5, "sequence_train_model"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 6, "sequence_predict"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 7, "uml_component"),
    ("pre_development/06_system_design/UML_DIAGRAMS.md", 8, "uml_class"),
    ("pre_development/07_data_science/DATA_SCIENCE_METHODOLOGY.md", 1, "data_science_workflow"),
    ("pre_development/08_ui_ux/SITEMAP.md", 1, "sitemap"),
    ("dataset/documentation/DATASET_GENERATION_REPORT.md", 1, "dataset_generation_pipeline"),
]

FENCE = re.compile(r"^```(mermaid|plantuml)\s*\n(.*?)^```\s*$", re.S | re.M)
CAPTION = re.compile(r"^\*Figure \d+\.\s*(.*?)\*\s*$")

PALETTE = {
    "rect": ("#E8EEF7", "#3B5B8C"),
    "round": ("#E8EEF7", "#3B5B8C"),
    "stadium": ("#EFE8F6", "#5E4383"),
    "cyl": ("#E9F3E6", "#3F6E2F"),
    "circle": ("#E8EEF7", "#3B5B8C"),
    "diamond": ("#FFF3DC", "#9A6A12"),
    "hex": ("#FFF3DC", "#9A6A12"),
    "flag": ("#E8EEF7", "#3B5B8C"),
    "start": ("#222222", "#222222"),
    "end": ("#FFFFFF", "#222222"),
}
EDGE_COLOR = "#333333"
CLUSTER_FILLS = ["#F7F9FC", "#FBF8F2", "#F4F8F3", "#F8F5FA", "#F5F7F9", "#FAF6F6"]


def blocks_of(path: Path):
    text = path.read_text(encoding="utf-8")
    out = []
    for m in FENCE.finditer(text):
        after = text[m.end():].lstrip("\n").splitlines()
        cap = ""
        if after:
            c = CAPTION.match(after[0].strip())
            cap = c.group(1) if c else ""
        out.append((m.group(1), m.group(2), cap))
    return out


def clean_label(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] == '"':
        s = s[1:-1]
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&amp;", "&").replace("#quot;", '"')
    return s.strip()


def wrap(s: str, width: int) -> str:
    out = []
    for line in s.split("\n"):
        out.extend(textwrap.wrap(line, width) or [""] if len(line) > width else [line])
    return "\n".join(out)


# --------------------------------------------------------------------------------------
# text measurement (points)
# --------------------------------------------------------------------------------------
_MFIG = plt.figure(dpi=72)
_MREN = _MFIG.canvas.get_renderer()
_CACHE: dict = {}


def text_size(s: str, size: float, weight="normal", style="normal"):
    key = (s, size, weight, style)
    if key not in _CACHE:
        t = _MFIG.text(0, 0, s if s else " ", fontsize=size, fontweight=weight, fontstyle=style, linespacing=1.25)
        bb = t.get_window_extent(_MREN)
        t.remove()
        _CACHE[key] = (bb.width, bb.height)
    return _CACHE[key]


# --------------------------------------------------------------------------------------
# graph model
# --------------------------------------------------------------------------------------
@dataclass
class Node:
    id: str
    label: str
    shape: str = "rect"
    w: float = 0
    h: float = 0
    x: float = 0
    y: float = 0
    cluster: str | None = None
    font: float = 10.0
    bold: bool = False


@dataclass
class Edge:
    u: str
    v: str
    label: str = ""
    style: str = "solid"  # solid | dotted | thick
    head: str = "arrow"  # arrow | none | cross
    pts: list = field(default_factory=list)
    lf: float | None = None


@dataclass
class Cluster:
    id: str
    title: str
    parent: str | None
    members: list = field(default_factory=list)


class Graph:
    def __init__(self):
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []
        self.clusters: dict[str, Cluster] = {}
        self.direction = "TB"

    def node(self, nid, label=None, shape=None, cluster=None):
        if nid not in self.nodes:
            self.nodes[nid] = Node(nid, nid if label is None else label, shape or "rect", cluster=cluster)
            if cluster:
                self.clusters[cluster].members.append(nid)
        else:
            n = self.nodes[nid]
            if label is not None:
                n.label = label
            if shape:
                n.shape = shape
        return self.nodes[nid]


# ---------------------------- flowchart parser ----------------------------------------
SHAPES = [("([", "])", "stadium"), ("[(", ")]", "cyl"), ("((", "))", "circle"), ("{{", "}}", "hex"),
          ("[", "]", "rect"), ("(", ")", "round"), ("{", "}", "diamond"), (">", "]", "flag")]
EDGE_PLAIN = re.compile(r"\s*(-\.->|-\.-x|\.-x|-->|---|==>|===|--x|--o|-\.-)(?:\|([^|]*)\|)?")
EDGE_TEXT = re.compile(r"\s*(--|-\.|==)\s+(\"[^\"]*\"|.+?)\s+(-->|\.->|\.-x|==>|---|--x|\.-)(?:\|([^|]*)\|)?")


def edge_style(op: str):
    style = "dotted" if "." in op else ("thick" if "=" in op else "solid")
    head = "cross" if op.endswith("x") else ("arrow" if op.endswith(">") else "none")
    return style, head


def parse_node(s: str, i: int):
    m = re.compile(r"\s*([A-Za-z_][\w]*)").match(s, i)
    if not m:
        return None
    nid, j = m.group(1), m.end()
    for op, cl, shape in SHAPES:
        if s.startswith(op, j):
            k = j + len(op)
            if k < len(s) and s[k] == '"':
                e = s.index('"', k + 1)
                label = s[k + 1:e]
                end = s.index(cl, e + 1)
            else:
                end = s.index(cl, k)
                label = s[k:end]
            return (nid, clean_label(label), shape), end + len(cl)
    return (nid, None, None), j


def parse_group(s: str, i: int):
    items = []
    r = parse_node(s, i)
    if not r:
        return None
    items.append(r[0])
    i = r[1]
    while True:
        m = re.compile(r"\s*&\s*").match(s, i)
        if not m:
            break
        r = parse_node(s, m.end())
        items.append(r[0])
        i = r[1]
    return items, i


def parse_flowchart(code: str) -> Graph:
    g = Graph()
    stack: list[str] = []
    lines = code.splitlines()
    head = lines[0].split()
    g.direction = {"TD": "TB"}.get(head[1], head[1]) if len(head) > 1 else "TB"
    for raw in lines[1:]:
        line = raw.split("%%")[0].rstrip()
        st = line.strip()
        if not st or st.startswith(("style ", "classDef ", "class ", "linkStyle ", "direction ", "click ")):
            continue
        if st.startswith("subgraph "):
            rest = st[len("subgraph "):].strip()
            m = re.match(r"([\w]+)\s*\[(.*)\]\s*$", rest)
            cid, title = (m.group(1), clean_label(m.group(2))) if m else (rest.split()[0], rest)
            g.clusters[cid] = Cluster(cid, title, stack[-1] if stack else None)
            stack.append(cid)
            continue
        if st == "end":
            stack.pop()
            continue
        cur = stack[-1] if stack else None
        r = parse_group(st, 0)
        if not r:
            continue
        left, i = r
        for nid, lab, shp in left:
            if nid in g.clusters:
                continue
            g.node(nid, lab, shp, cur if nid not in g.nodes else None)
        while i < len(st):
            m = EDGE_PLAIN.match(st, i)
            label = ""
            if m:
                op, label = m.group(1), (m.group(2) or "")
            else:
                m = EDGE_TEXT.match(st, i)
                if not m:
                    break
                op, label = m.group(3), m.group(2)
                if m.group(1) == "-.":
                    op = "-." + op
                elif m.group(1) == "==":
                    op = "=" + op
            i = m.end()
            r = parse_group(st, i)
            right, i = r
            for nid, lab, shp in right:
                if nid in g.clusters:
                    continue
                g.node(nid, lab, shp, cur if nid not in g.nodes else None)
            style, headk = edge_style(op)
            for a, _, _ in left:
                for b, _, _ in right:
                    g.edges.append(Edge(a, b, clean_label(label), style, headk))
            left = right
    for n in g.nodes.values():
        if n.shape == "circle" and n.label == "●":
            n.shape, n.label = "start", ""
        elif n.shape == "circle" and n.label == "◉":
            n.shape, n.label = "end", ""
    return g


def parse_state(code: str) -> Graph:
    g = Graph()
    g.direction = "TB"
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        m = re.match(r"(\[\*\]|\w+)\s*-->\s*(\[\*\]|\w+)\s*(?::\s*(.*))?$", st)
        if not m:
            continue
        a, b, lab = m.group(1), m.group(2), m.group(3) or ""
        a = "__start" if a == "[*]" else a
        b = "__end" if b == "[*]" else b
        for nid in (a, b):
            if nid == "__start":
                g.node(nid, "", "start")
            elif nid == "__end":
                g.node(nid, "", "end")
            else:
                g.node(nid, nid, "round")
        g.edges.append(Edge(a, b, lab))
    return g


# --------------------------------------------------------------------------------------
# sizing
# --------------------------------------------------------------------------------------
def size_nodes(g: Graph, font=10.0, wrap_at=34, min_w=70):
    for n in g.nodes.values():
        n.font = font
        n.label = wrap(n.label, wrap_at)
        tw, th = text_size(n.label, font, "bold" if n.bold else "normal")
        if n.shape in ("start", "end"):
            n.w = n.h = 18
        elif n.shape == "circle":
            d = max(tw, th) + 18
            n.w = n.h = max(d, 46)
        elif n.shape == "diamond":
            n.w, n.h = tw * 1.45 + 26, th * 1.55 + 22
        elif n.shape == "hex":
            n.w, n.h = tw + 40, th + 16
        elif n.shape == "cyl":
            n.w, n.h = max(tw + 24, min_w), th + 28
        else:
            n.w, n.h = max(tw + 22, min_w), th + 14


# --------------------------------------------------------------------------------------
# automatic layered layout (Sugiyama-style)
# --------------------------------------------------------------------------------------
def layered_layout(g: Graph, layer_gap=46, node_gap=26, iterations=40):
    ids = list(g.nodes)
    order_idx = {n: i for i, n in enumerate(ids)}
    succ = {n: [] for n in ids}
    for e in g.edges:
        if e.u != e.v:
            succ[e.u].append(e.v)
    # cycle removal by DFS in declaration order
    state, back = {}, set()

    def dfs(v):
        state[v] = 1
        for w in succ[v]:
            if state.get(w) == 1:
                back.add((v, w))
            elif w not in state:
                dfs(w)
        state[v] = 2

    sys.setrecursionlimit(10000)
    for v in ids:
        if v not in state:
            dfs(v)
    dag = []
    for e in g.edges:
        if e.u == e.v:
            continue
        dag.append((e.v, e.u, e) if (e.u, e.v) in back else (e.u, e.v, e))
    preds = {n: [] for n in ids}
    for a, b, _ in dag:
        preds[b].append(a)
    layer = {}
    indeg = {n: len(preds[n]) for n in ids}
    queue = [n for n in ids if indeg[n] == 0]
    topo = []
    while queue:
        v = queue.pop(0)
        topo.append(v)
        for a, b, _ in dag:
            if a == v:
                indeg[b] -= 1
                if indeg[b] == 0:
                    queue.append(b)
    for v in topo:
        layer[v] = max([layer[p] + 1 for p in preds[v]], default=0)
    # dummies
    vnodes = {n: (g.nodes[n].w, g.nodes[n].h) for n in ids}
    chains = []
    adj_pairs = []
    k = 0
    for a, b, e in dag:
        path = [a]
        for L in range(layer[a] + 1, layer[b]):
            d = f"__d{k}"
            k += 1
            layer[d] = L
            vnodes[d] = (8, 8)
            path.append(d)
        path.append(b)
        chains.append((e, path, (e.u, e.v) in back or (e.u != a)))
        for i in range(len(path) - 1):
            adj_pairs.append((path[i], path[i + 1]))
    nl = max(layer.values()) + 1
    layers = [[] for _ in range(nl)]
    for v in sorted(layer, key=lambda x: (order_idx.get(x, 10 ** 6 + int(x[3:]) if x.startswith("__d") else 0))):
        layers[layer[v]].append(v)
    up = {v: [] for v in layer}
    down = {v: [] for v in layer}
    for a, b in adj_pairs:
        down[a].append(b)
        up[b].append(a)

    def crossings(ls):
        pos = {v: i for l in ls for i, v in enumerate(l)}
        c = 0
        for L in range(len(ls) - 1):
            es = [(pos[a], pos[b]) for a in ls[L] for b in down[a]]
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    if (es[i][0] - es[j][0]) * (es[i][1] - es[j][1]) < 0:
                        c += 1
        return c

    best = [l[:] for l in layers]
    bestc = crossings(best)
    for it in range(24):
        pos = {v: i for l in layers for i, v in enumerate(l)}
        rng = range(1, nl) if it % 2 == 0 else range(nl - 2, -1, -1)
        for L in rng:
            nb = up if it % 2 == 0 else down
            key = {}
            for v in layers[L]:
                ps = [pos[u] for u in nb[v]]
                key[v] = sum(ps) / len(ps) if ps else pos[v]
            layers[L].sort(key=lambda v: key[v])
            for i, v in enumerate(layers[L]):
                pos[v] = i
        c = crossings(layers)
        if c < bestc:
            best, bestc = [l[:] for l in layers], c
    layers = best
    horizontal = g.direction in ("LR", "RL")

    def csize(v):  # cross-axis size
        w, h = vnodes[v]
        return h if horizontal else w

    def msize(v):
        w, h = vnodes[v]
        return w if horizontal else h

    cross = {}
    for l in layers:
        tot = sum(csize(v) for v in l) + node_gap * (len(l) - 1)
        x = -tot / 2
        for v in l:
            cross[v] = x + csize(v) / 2
            x += csize(v) + node_gap
    for it in range(iterations):
        rng = range(nl) if it % 2 == 0 else range(nl - 1, -1, -1)
        for L in rng:
            l = layers[L]
            want = []
            for v in l:
                nb = up[v] + down[v]
                want.append(sum(cross[u] for u in nb) / len(nb) if nb else cross[v])
            a = want[:]
            for i in range(1, len(l)):
                a[i] = max(a[i], a[i - 1] + (csize(l[i - 1]) + csize(l[i])) / 2 + node_gap)
            b = want[:]
            for i in range(len(l) - 2, -1, -1):
                b[i] = min(b[i], b[i + 1] - (csize(l[i + 1]) + csize(l[i])) / 2 - node_gap)
            for i, v in enumerate(l):
                cross[v] = (a[i] + b[i]) / 2
    main, m = {}, 0.0
    for L, l in enumerate(layers):
        ms = max(msize(v) for v in l)
        for v in l:
            main[v] = m + ms / 2
        m += ms + layer_gap
    for v in ids:
        n = g.nodes[v]
        if horizontal:
            n.x, n.y = main[v], cross[v]
        else:
            n.x, n.y = cross[v], main[v]
    for e, path, rev in chains:
        pts = []
        for v in path:
            pts.append((main[v], cross[v]) if horizontal else (cross[v], main[v]))
        if e.u != path[0]:
            pts = pts[::-1]
        e.pts = pts
    for e in g.edges:
        if e.u == e.v:
            n = g.nodes[e.u]
            e.pts = [(n.x, n.y), (n.x, n.y)]


def grid_layout(g: Graph, pos: dict, colw: float, rowh: float, wp=None, lf=None):
    missing = set(g.nodes) - set(pos)
    assert not missing, f"no grid position for {missing}"
    for nid, (c, r) in pos.items():
        g.nodes[nid].x, g.nodes[nid].y = c * colw, r * rowh
    for e in g.edges:
        key = f"{e.u}>{e.v}"
        if lf and key in lf:
            e.lf = lf[key]
        if e.u in g.nodes and e.v in g.nodes:
            a, b = g.nodes[e.u], g.nodes[e.v]
            mids = [(c * colw, r * rowh) for c, r in (wp or {}).get(key, [])]
            e.pts = [(a.x, a.y)] + mids + [(b.x, b.y)]


# --------------------------------------------------------------------------------------
# drawing helpers
# --------------------------------------------------------------------------------------
def boundary(n: Node, toward):
    """Point on the node outline on the ray from its centre towards `toward`."""
    dx, dy = toward[0] - n.x, toward[1] - n.y
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return n.x, n.y
    a, b = n.w / 2, n.h / 2
    if n.shape in ("circle", "start", "end"):
        r = a
        d = math.hypot(dx, dy)
        return n.x + dx / d * r, n.y + dy / d * r
    if n.shape == "diamond":
        t = 1 / (abs(dx) / a + abs(dy) / b)
    elif n.shape == "stadium" and False:
        t = 1
    else:
        t = min(a / abs(dx) if dx else 1e9, b / abs(dy) if dy else 1e9)
    return n.x + dx * t, n.y + dy * t


def draw_node(ax, n: Node, fill=None, edge=None):
    f, ec = PALETTE.get(n.shape, PALETTE["rect"])
    f, ec = fill or f, edge or ec
    x0, y0 = n.x - n.w / 2, n.y - n.h / 2
    lw = 1.1
    if n.shape == "rect" or n.shape == "flag":
        ax.add_patch(patches.Rectangle((x0, y0), n.w, n.h, fc=f, ec=ec, lw=lw, zorder=3))
    elif n.shape == "round":
        ax.add_patch(patches.FancyBboxPatch((x0, y0), n.w, n.h, boxstyle="round,pad=0,rounding_size=7", fc=f, ec=ec, lw=lw, zorder=3))
    elif n.shape == "stadium":
        ax.add_patch(patches.FancyBboxPatch((x0, y0), n.w, n.h, boxstyle=f"round,pad=0,rounding_size={n.h / 2}", fc=f, ec=ec, lw=lw, zorder=3))
    elif n.shape == "cyl":
        e = 9
        ax.add_patch(patches.Rectangle((x0, y0 + e / 2), n.w, n.h - e, fc=f, ec="none", zorder=3))
        ax.add_patch(patches.Ellipse((n.x, y0 + e / 2), n.w, e, fc=f, ec=ec, lw=lw, zorder=3.2))
        ax.add_patch(patches.Arc((n.x, y0 + n.h - e / 2), n.w, e, theta1=0, theta2=180, ec=ec, lw=lw, zorder=3.2))
        ax.plot([x0, x0], [y0 + e / 2, y0 + n.h - e / 2], color=ec, lw=lw, zorder=3.2)
        ax.plot([x0 + n.w, x0 + n.w], [y0 + e / 2, y0 + n.h - e / 2], color=ec, lw=lw, zorder=3.2)
    elif n.shape in ("circle", "start", "end"):
        ax.add_patch(patches.Circle((n.x, n.y), n.w / 2, fc=f, ec=ec, lw=lw, zorder=3))
        if n.shape == "end":
            ax.add_patch(patches.Circle((n.x, n.y), n.w / 2 - 4, fc="#222222", ec="none", zorder=3.1))
    elif n.shape == "diamond":
        ax.add_patch(patches.Polygon([(n.x, y0), (x0 + n.w, n.y), (n.x, y0 + n.h), (x0, n.y)], fc=f, ec=ec, lw=lw, zorder=3))
    elif n.shape == "hex":
        s = 12
        ax.add_patch(patches.Polygon([(x0 + s, y0), (x0 + n.w - s, y0), (x0 + n.w, n.y), (x0 + n.w - s, y0 + n.h), (x0 + s, y0 + n.h), (x0, n.y)], fc=f, ec=ec, lw=lw, zorder=3))
    if n.label:
        ax.text(n.x, n.y + (3 if n.shape == "cyl" else 0), n.label, ha="center", va="center", fontsize=n.font,
                fontweight="bold" if n.bold else "normal", linespacing=1.25, zorder=4)


def arrow_head(ax, p, d, kind, color=EDGE_COLOR, size=7):
    dx, dy = d
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    if kind == "arrow":
        base = (p[0] - ux * size * 1.5, p[1] - uy * size * 1.5)
        ax.add_patch(patches.Polygon([p, (base[0] + px * size * 0.55, base[1] + py * size * 0.55), (base[0] - px * size * 0.55, base[1] - py * size * 0.55)], fc=color, ec=color, lw=0.5, zorder=5))
    elif kind == "open":
        base = (p[0] - ux * size * 1.5, p[1] - uy * size * 1.5)
        ax.plot([base[0] + px * size * 0.6, p[0], base[0] - px * size * 0.6], [base[1] + py * size * 0.6, p[1], base[1] - py * size * 0.6], color=color, lw=1, zorder=5)
    elif kind == "cross":
        c = (p[0] - ux * 5, p[1] - uy * 5)
        s = 4.5
        ax.plot([c[0] - s * (ux + px), c[0] + s * (ux + px)], [c[1] - s * (uy + py), c[1] + s * (uy + py)], color=color, lw=1.3, zorder=5)
        ax.plot([c[0] - s * (ux - px), c[0] + s * (ux - px)], [c[1] - s * (uy - py), c[1] + s * (uy - py)], color=color, lw=1.3, zorder=5)
    elif kind == "triangle":
        base = (p[0] - ux * size * 1.8, p[1] - uy * size * 1.8)
        ax.add_patch(patches.Polygon([p, (base[0] + px * size, base[1] + py * size), (base[0] - px * size, base[1] - py * size)], fc="white", ec=color, lw=1, zorder=5))
    elif kind in ("diamond_filled", "diamond_open"):
        s = size
        tip = p
        mid = (p[0] - ux * s * 1.4, p[1] - uy * s * 1.4)
        back = (p[0] - ux * s * 2.8, p[1] - uy * s * 2.8)
        ax.add_patch(patches.Polygon([tip, (mid[0] + px * s * 0.6, mid[1] + py * s * 0.6), back, (mid[0] - px * s * 0.6, mid[1] - py * s * 0.6)],
                                     fc=color if kind == "diamond_filled" else "white", ec=color, lw=1, zorder=5))


def smooth_path(pts):
    if len(pts) <= 2:
        return MPath(pts, [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1))
    verts, codes = [pts[0]], [MPath.MOVETO]
    for i in range(1, len(pts) - 1):
        mid = ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
        verts += [pts[i], mid if i < len(pts) - 2 else pts[-1]]
        codes += [MPath.CURVE3, MPath.CURVE3]
    return MPath(verts, codes)


def point_along(pts, frac=0.5):
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) or 1
    t = tot * frac
    for i, s in enumerate(seg):
        if t <= s or i == len(seg) - 1:
            r = t / s if s else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r)
        t -= s
    return pts[-1]


def draw_edges(ax, g: Graph, label_font=8.5, curve_pairs=True, label_frac=0.5, boxes=None, pair_offset=14):
    pairs = {(e.u, e.v) for e in g.edges}
    drawn_labels = set()

    def resolve(i):
        if i in g.nodes:
            return g.nodes[i]
        x0, y0, x1, y1 = boxes[i]
        return Node(i, "", "rect", x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2)

    for e in g.edges:
        a, b = resolve(e.u), resolve(e.v)
        if not (e.u in g.nodes and e.v in g.nodes):
            e.pts = []
        ls = {"solid": "-", "dotted": (0, (3, 2.5)), "thick": "-"}[e.style]
        lw = 2.2 if e.style == "thick" else 1.05
        if e.u == e.v:  # self loop above-right
            cx, cy = a.x + a.w / 2, a.y - a.h / 2
            ax.add_patch(patches.Arc((cx, cy), 34, 30, theta1=-200, theta2=95, ec=EDGE_COLOR, lw=lw, ls=ls, zorder=2))
            arrow_head(ax, (cx - 2, cy + 14), (-1, 0.2), "arrow")
            if e.label:
                ax.text(cx + 20, cy - 18, wrap(e.label, 26), fontsize=label_font, ha="left", va="center", fontstyle="italic", zorder=6,
                        bbox=dict(fc="white", ec="none", pad=1.2))
            continue
        pts = list(e.pts) if e.pts else [(a.x, a.y), (b.x, b.y)]
        bend = curve_pairs and (e.v, e.u) in pairs and len(pts) == 2
        if bend:
            # offset the straight line sideways so that the two directions do not overlap
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
            L = math.hypot(dx, dy) or 1
            off = pair_offset
            ox, oy = -dy / L * off, dx / L * off
            mid = ((pts[0][0] + pts[1][0]) / 2 + ox, (pts[0][1] + pts[1][1]) / 2 + oy)
            pts = [pts[0], mid, pts[1]]
        p0 = boundary(a, pts[1])
        p1 = boundary(b, pts[-2])
        if e.head in ("arrow", "cross"):
            # stop slightly short so the arrowhead tip touches the outline
            pass
        full = [p0] + pts[1:-1] + [p1]
        path = smooth_path(full)
        ax.add_patch(patches.PathPatch(path, fc="none", ec=EDGE_COLOR, lw=lw, ls=ls, zorder=2, capstyle="round"))
        if e.head != "none":
            arrow_head(ax, p1, (p1[0] - full[-2][0], p1[1] - full[-2][1]), e.head)
        dup = e.label and ((e.label, "src", e.u) in drawn_labels or (e.label, "dst", e.v) in drawn_labels)
        if e.label and not dup:
            drawn_labels.update({(e.label, "src", e.u), (e.label, "dst", e.v)})
            lp = point_along(full, e.lf if e.lf is not None else label_frac)
            lw_, lh_ = text_size(wrap(e.label, 30), label_font)
            LABEL_BOXES.append((lp[0] - lw_ / 2, lp[1] - lh_ / 2, lp[0] + lw_ / 2, lp[1] + lh_ / 2))
            ax.text(lp[0], lp[1], wrap(e.label, 30), fontsize=label_font, ha="center", va="center", fontstyle="italic",
                    zorder=6, linespacing=1.2, bbox=dict(fc="white", ec="none", pad=1.2, alpha=0.95))


LABEL_BOXES: list = []


def cluster_boxes(g: Graph, pad=14, title_font=10.5):
    boxes = {}

    def members_bbox(cid):
        xs0, ys0, xs1, ys1 = [], [], [], []
        for m in g.clusters[cid].members:
            n = g.nodes[m]
            xs0.append(n.x - n.w / 2)
            xs1.append(n.x + n.w / 2)
            ys0.append(n.y - n.h / 2)
            ys1.append(n.y + n.h / 2)
        for c in g.clusters.values():
            if c.parent == cid:
                b = members_bbox(c.id)
                xs0.append(b[0])
                ys0.append(b[1])
                xs1.append(b[2])
                ys1.append(b[3])
        _, th = text_size(g.clusters[cid].title, title_font, "bold")
        bb = (min(xs0) - pad, min(ys0) - pad - th - 6, max(xs1) + pad, max(ys1) + pad)
        boxes[cid] = bb
        return bb

    for c in g.clusters.values():
        if c.parent is None:
            members_bbox(c.id)
    return boxes


def draw_clusters(ax, g: Graph, boxes, title_font=10.5):
    def depth(cid):
        d, p = 0, g.clusters[cid].parent
        while p:
            d, p = d + 1, g.clusters[p].parent
        return d

    for i, cid in enumerate(sorted(boxes, key=depth)):
        x0, y0, x1, y1 = boxes[cid]
        ax.add_patch(patches.FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=6",
                                            fc=CLUSTER_FILLS[i % len(CLUSTER_FILLS)], ec="#8A94A6", lw=1, ls=(0, (4, 2)), zorder=0.5 + depth(cid) * 0.1))
        ax.text(x0 + 8, y0 + 5, g.clusters[cid].title, ha="left", va="top", fontsize=title_font, fontweight="bold",
                color="#2E3B4E", zorder=1)


def finish(fig, ax, bounds, name, title=None, margin=16):
    x0, y0, x1, y1 = bounds
    x0, y0, x1, y1 = x0 - margin, y0 - margin, x1 + margin, y1 + margin
    if title:
        y0 -= 26
        ax.text((x0 + x1) / 2, y0 + 8, title, ha="center", va="top", fontsize=12.5, fontweight="bold")
    w, h = x1 - x0, y1 - y0
    fig.set_size_inches(w / 72, h / 72)
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)  # y grows downward
    ax.set_aspect("equal")
    ax.axis("off")
    save(fig, name)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    w, h = fig.get_size_inches()
    dpi = 300 if max(w, h) < 12 else (220 if max(w, h) < 20 else 160)
    fig.savefig(OUT / f"{name}.png", dpi=dpi, facecolor="white")
    fig.savefig(OUT / f"{name}.svg", facecolor="white")
    fig.savefig(OUT / f"{name}.pdf", facecolor="white")
    plt.close(fig)


def graph_bounds(g: Graph, boxes=None, extra=()):
    xs0 = [n.x - n.w / 2 for n in g.nodes.values()]
    xs1 = [n.x + n.w / 2 for n in g.nodes.values()]
    ys0 = [n.y - n.h / 2 for n in g.nodes.values()]
    ys1 = [n.y + n.h / 2 for n in g.nodes.values()]
    for e in g.edges:
        for p in e.pts:
            xs0.append(p[0]); xs1.append(p[0]); ys0.append(p[1]); ys1.append(p[1])
        if e.u == e.v:
            n = g.nodes[e.u]
            xs1.append(n.x + n.w / 2 + 110)
            ys0.append(n.y - n.h / 2 - 34)
    for b in (boxes or {}).values():
        xs0.append(b[0]); ys0.append(b[1]); xs1.append(b[2]); ys1.append(b[3])
    for b in list(extra) + LABEL_BOXES:
        xs0.append(b[0]); ys0.append(b[1]); xs1.append(b[2]); ys1.append(b[3])
    return min(xs0), min(ys0), max(xs1), max(ys1)


def render_graph(g: Graph, name, font=10, wrap_at=34, layer_gap=46, node_gap=26, grid=None, label_font=8.5,
                 bold_nodes=(), label_frac=0.5, fills=None, direction=None, pair_offset=14):
    if direction:
        g.direction = direction
    for nid in bold_nodes:
        g.nodes[nid].bold = True
    LABEL_BOXES.clear()
    size_nodes(g, font, wrap_at)
    if grid:
        grid_layout(g, grid["pos"], grid["colw"], grid["rowh"], grid.get("wp"), grid.get("lf"))
    else:
        layered_layout(g, layer_gap, node_gap)
    boxes = cluster_boxes(g) if g.clusters else {}
    fig, ax = plt.subplots()
    if boxes:
        draw_clusters(ax, g, boxes)
    draw_edges(ax, g, label_font, label_frac=label_frac, boxes=boxes, pair_offset=pair_offset)
    for n in g.nodes.values():
        fc = (fills or {}).get(n.id)
        draw_node(ax, n, *(fc if fc else (None, None)))
    finish(fig, ax, graph_bounds(g, boxes), name)


# --------------------------------------------------------------------------------------
# sequence diagrams
# --------------------------------------------------------------------------------------
def render_sequence(code: str, name: str):
    parts, kinds, labels, events = [], {}, {}, []
    autonumber = False
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        if not st:
            continue
        if st == "autonumber":
            autonumber = True
            continue
        m = re.match(r"(actor|participant)\s+(\w+)(?:\s+as\s+(.*))?$", st)
        if m:
            parts.append(m.group(2))
            kinds[m.group(2)] = m.group(1)
            labels[m.group(2)] = (m.group(3) or m.group(2)).strip()
            continue
        m = re.match(r"(\w+)\s*(-->>|->>|-->|->|-x|--x)\s*(\w+)\s*:\s*(.*)$", st)
        if m:
            events.append(("msg", m.group(1), m.group(3), m.group(2), m.group(4)))
            continue
        m = re.match(r"(alt|loop|opt|else|par|and|critical)\b\s*(.*)$", st)
        if m:
            events.append((m.group(1), m.group(2)))
            continue
        if st == "end":
            events.append(("end",))
    font = 11
    idx = {p: i for i, p in enumerate(parts)}
    head_w = {p: max(text_size(labels[p], 10, "bold")[0] + 24, 96) for p in parts}
    gaps = [max((head_w[parts[i]] + head_w[parts[i + 1]]) / 2 + 14, 96) for i in range(len(parts) - 1)]
    selfw = [0.0] * len(parts)
    n = 0
    for ev in events:
        if ev[0] != "msg":
            continue
        n += 1
        lab = (f"{n}. " if autonumber else "") + ev[4]
        lw = text_size(wrap(lab, 30), font)[0] + 26
        i, j = sorted((idx[ev[1]], idx[ev[2]]))
        if i == j:
            selfw[i] = max(selfw[i], lw + 30)
            continue
        have = sum(gaps[i:j])
        if have < lw:
            for k in range(i, j):
                gaps[k] += (lw - have) / (j - i)
    for i in range(len(parts) - 1):
        gaps[i] = max(gaps[i], selfw[i])
    xs = [0.0]
    for gp in gaps:
        xs.append(xs[-1] + gp)
    X = {p: xs[i] for i, p in enumerate(parts)}
    fig, ax = plt.subplots()
    top = 0.0
    head_h = 40
    y = top + head_h + 28
    frames, stack = [], []
    n = 0
    msgs = []
    for ev in events:
        if ev[0] == "msg":
            n += 1
            _, a, b, op, text = ev
            lab = wrap(ev[4], 30)
            th = text_size(lab, font)[1]
            y += th + 6
            msgs.append((a, b, op, lab, y, n))
            for fr in stack:
                fr["parts"].update([a, b])
            y += 10 if a != b else 30
        elif ev[0] in ("alt", "loop", "opt", "par", "critical"):
            fr = {"kind": ev[0], "label": ev[1], "y0": y, "elses": [], "parts": set()}
            stack.append(fr)
            y += 30
        elif ev[0] in ("else", "and"):
            stack[-1]["elses"].append((y, ev[1]))
            y += 26
        elif ev[0] == "end":
            fr = stack.pop()
            fr["y1"] = y
            for p_ in stack:
                p_["parts"].update(fr["parts"])
            frames.append(fr)
            y += 14
    bottom = y + 10
    # lifelines and heads
    for p in parts:
        x = X[p]
        ax.plot([x, x], [top + head_h, bottom], color="#888888", lw=0.9, ls=(0, (4, 3)), zorder=1)
        w = head_w[p]
        for yy in (top, bottom):
            if kinds[p] == "actor":
                cy = yy + 8
                ax.add_patch(patches.Circle((x, cy - 1), 5, fc="white", ec="#333333", lw=1, zorder=3))
                ax.plot([x, x], [cy + 4, cy + 14], color="#333333", lw=1, zorder=3)
                ax.plot([x - 8, x + 8], [cy + 8, cy + 8], color="#333333", lw=1, zorder=3)
                ax.plot([x - 6, x, x + 6], [cy + 22, cy + 14, cy + 22], color="#333333", lw=1, zorder=3)
                ax.text(x, yy + 34, labels[p], ha="center", va="center", fontsize=10, fontweight="bold", zorder=4,
                        bbox=dict(fc="white", ec="none", pad=1))
            else:
                ax.add_patch(patches.FancyBboxPatch((x - w / 2, yy), w, head_h - 6, boxstyle="round,pad=0,rounding_size=4",
                                                    fc="#E8EEF7", ec="#3B5B8C", lw=1.1, zorder=3))
                ax.text(x, yy + (head_h - 6) / 2, labels[p], ha="center", va="center", fontsize=10, fontweight="bold", zorder=4)
    # frames
    for fr in sorted(frames, key=lambda f: f["y0"]):
        ps = [X[p] for p in fr["parts"]] or [xs[0], xs[-1]]
        x0, x1 = min(ps) - 70, max(ps) + 70
        ax.add_patch(patches.Rectangle((x0, fr["y0"]), x1 - x0, fr["y1"] - fr["y0"], fc="none", ec="#6B7A90", lw=1, zorder=1.5))
        tag = fr["kind"]
        tw = text_size(tag, 9, "bold")[0] + 14
        ax.add_patch(patches.Polygon([(x0, fr["y0"]), (x0 + tw, fr["y0"]), (x0 + tw, fr["y0"] + 11), (x0 + tw - 6, fr["y0"] + 17), (x0, fr["y0"] + 17)],
                                     fc="#E4E9F1", ec="#6B7A90", lw=1, zorder=1.6))
        ax.text(x0 + 6, fr["y0"] + 8.5, tag, fontsize=9, fontweight="bold", va="center", zorder=1.7)
        ax.text(x0 + tw + 8, fr["y0"] + 8.5, f"[{fr['label']}]", fontsize=9, va="center", fontstyle="italic", zorder=1.7)
        for ey, el in fr["elses"]:
            ax.plot([x0, x1], [ey, ey], color="#6B7A90", lw=1, ls=(0, (4, 3)), zorder=1.5)
            ax.text(x0 + 8, ey + 9, f"[{el}]", fontsize=9, va="center", fontstyle="italic", zorder=1.7)
    # messages
    for a, b, op, lab, yy, num in msgs:
        dashed = op.startswith("--")
        ls = (0, (4, 3)) if dashed else "-"
        txt = lab
        if a == b:
            x = X[a]
            ax.plot([x, x + 30, x + 30, x + 4], [yy, yy, yy + 18, yy + 18], color=EDGE_COLOR, lw=1, ls=ls, zorder=2)
            arrow_head(ax, (x + 1, yy + 18), (-1, 0), "arrow", size=6)
            ax.text(x + 36, yy - 2, txt, fontsize=font, ha="left", va="bottom", zorder=4, linespacing=1.2)
            if autonumber:
                ax.add_patch(patches.Circle((x, yy), 6.5, fc="#333333", ec="none", zorder=5))
                ax.text(x, yy, str(num), color="white", fontsize=6.5, ha="center", va="center", zorder=6, fontweight="bold")
            continue
        x0, x1 = X[a], X[b]
        d = 1 if x1 > x0 else -1
        ax.plot([x0, x1 - d * 2], [yy, yy], color=EDGE_COLOR, lw=1, ls=ls, zorder=2)
        arrow_head(ax, (x1, yy), (d, 0), "arrow" if ">>" in op else "open", size=6)
        ax.text((x0 + x1) / 2, yy - 3, txt, fontsize=font, ha="center", va="bottom", zorder=4, linespacing=1.2)
        if autonumber:
            ax.add_patch(patches.Circle((x0, yy), 6.5, fc="#333333", ec="none", zorder=5))
            ax.text(x0, yy, str(num), color="white", fontsize=6.5, ha="center", va="center", zorder=6, fontweight="bold")
    xmin = xs[0] - max(head_w.values()) / 2 - 80
    xmax = xs[-1] + max(head_w.values()) / 2 + max(80, selfw[-1])
    finish(fig, ax, (xmin, top - 4, xmax, bottom + head_h), name)


# --------------------------------------------------------------------------------------
# gantt
# --------------------------------------------------------------------------------------
def render_gantt(code: str, name: str):
    title, sections, cur = "", [], None
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        if not st or st.startswith("%%"):
            continue
        if st.startswith("title "):
            title = st[6:].strip()
        elif st.startswith("section "):
            cur = (st[8:].strip(), [])
            sections.append(cur)
        elif ":" in st and cur is not None and not st.startswith(("dateFormat", "axisFormat")):
            label, spec = st.split(":", 1)
            bits = [b.strip() for b in spec.split(",")]
            nums = [b for b in bits if re.fullmatch(r"\d+(\.\d+)?", b)]
            tags = [b for b in bits if b in ("done", "crit", "active", "milestone")]
            cur[1].append((label.strip(), float(nums[0]), float(nums[1]), tags))
    rows = []
    for sec, tasks in sections:
        rows.append(("section", sec))
        for t in tasks:
            rows.append(("task", t))
    fig, ax = plt.subplots(figsize=(11.5, 0.34 * len(rows) + 1.4))
    ymax = len(rows)
    end = max(t[2] for _, ts in sections for t in ts)
    for i, (kind, item) in enumerate(rows):
        y = i
        if kind == "section":
            ax.axhspan(y - 0.5, y + 0.5, color="#E4E9F1", zorder=0)
            ax.text(-0.3, y, item, ha="right", va="center", fontsize=9.5, fontweight="bold", color="#1F2D3D")
        else:
            label, s, e, tags = item
            color = "#9AA5B1" if "done" in tags else ("#C0504D" if "crit" in tags else "#4F81BD")
            ax.barh(y, e - s, left=s, height=0.62, color=color, edgecolor="#2E3B4E", lw=0.6, zorder=3)
            ax.text(-0.3, y, label, ha="right", va="center", fontsize=9)
            ax.text(e + 0.2, y, f"W{int(s)}–W{int(e)}" + (" (done)" if "done" in tags else ""), ha="left", va="center", fontsize=7.5, color="#444444")
    ax.set_ylim(ymax - 0.5, -0.5)
    ax.set_xlim(0, math.ceil(end / 2) * 2 + 1)
    ax.set_xticks(range(0, int(math.ceil(end / 2) * 2) + 1, 2))
    ax.set_xticklabels([f"W{w}" for w in range(0, int(math.ceil(end / 2) * 2) + 1, 2)], fontsize=8.5)
    ax.set_yticks([])
    ax.grid(axis="x", color="#D5DAE1", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_xlabel("Relative project week (W0 = project start; calendar dates to be set once the academic calendar is known)", fontsize=8.5)
    ax.set_title(title, fontsize=11.5, fontweight="bold", pad=10)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc="#4F81BD", ec="#2E3B4E", label="Planned"), Patch(fc="#9AA5B1", ec="#2E3B4E", label="Done"),
                       Patch(fc="#C0504D", ec="#2E3B4E", label="Buffer (critical)")], loc="upper right", fontsize=8, frameon=True)
    fig.tight_layout()
    fig.subplots_adjust(left=0.36)
    save(fig, name)


# --------------------------------------------------------------------------------------
# quadrant chart
# --------------------------------------------------------------------------------------
def render_quadrant(code: str, name: str):
    q, pts, title, xa, ya = {}, [], "", ("", ""), ("", "")
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        if st.startswith("title "):
            title = st[6:]
        elif st.startswith("x-axis "):
            xa = tuple(s.strip() for s in st[7:].split("-->"))
        elif st.startswith("y-axis "):
            ya = tuple(s.strip() for s in st[7:].split("-->"))
        elif st.startswith("quadrant-"):
            k, v = st.split(" ", 1)
            q[int(k[-1])] = v
        else:
            m = re.match(r"(.+?):\s*\[([\d.]+),\s*([\d.]+)\]", st)
            if m:
                pts.append((m.group(1), float(m.group(2)), float(m.group(3))))
    fig, ax = plt.subplots(figsize=(7.6, 7.2))
    cols = {1: "#E3ECF8", 2: "#EEF4E8", 3: "#F4F4F4", 4: "#FBF1E3"}
    for k, (x0, y0) in {1: (0.5, 0.5), 2: (0, 0.5), 3: (0, 0), 4: (0.5, 0)}.items():
        ax.add_patch(patches.Rectangle((x0, y0), 0.5, 0.5, fc=cols[k], ec="white", lw=2, zorder=0))
        ty, va = (y0 + 0.47, "top") if y0 >= 0.5 else (y0 + 0.03, "bottom")
        ax.text(x0 + 0.25, ty, q.get(k, ""), ha="center", va=va, fontsize=11, fontweight="bold", color="#3A4A5E")
    offsets = {}
    for lab, x, y in pts:
        ax.scatter([x], [y], s=42, color="#2F5597", zorder=3, edgecolor="white", lw=0.8)
        dx, ha = (0.018, "left") if x < 0.82 else (-0.018, "right")
        ax.text(x + dx, y + 0.004, lab, fontsize=9, ha=ha, va="center", zorder=4)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel(f"{xa[0]}   →   {xa[1]}", fontsize=10)
    ax.set_ylabel(f"{ya[0]}   →   {ya[1]}", fontsize=10)
    ax.set_title(title, fontsize=12, fontweight="bold")
    fig.tight_layout()
    save(fig, name)


# --------------------------------------------------------------------------------------
# ER diagram (crow's foot)
# --------------------------------------------------------------------------------------
ER_GRID = {  # column, row
    "REPORTS": (0, 0), "JOBS": (0, 1.1), "AUDIT_LOGS": (0, 2.2),
    "USERS": (1, 0), "DATASET_SHARES": (1, 1.15),
    "DATASETS": (2, 0), "DATASET_VERSIONS": (2, 1.4),
    "VALIDATION_RUNS": (1, 2.55), "VALIDATION_ISSUES": (0, 3.55), "CLEANING_OPERATIONS": (2, 3.0),
    "FEATURE_SETS": (3, 1.4), "FEATURE_SET_ITEMS": (3, 2.55), "FEATURE_DEFINITIONS": (3, 3.55),
    "MODELS": (4, 1.4), "PREDICTION_RUNS": (4, 2.55), "PREDICTION_RESULTS": (4, 3.55), "REVIEW_NOTES": (5, 3.55),
}
ER_WAYPOINTS = {("USERS", "REVIEW_NOTES"): [(1, -0.62), (5, -0.62)]}
ER_LABEL_FRAC = {("DATASET_VERSIONS", "PREDICTION_RUNS"): 0.78, ("FEATURE_SETS", "FEATURE_SET_ITEMS"): 0.3, ("USERS", "REVIEW_NOTES"): 0.5}


def parse_er(code: str):
    ents, rels, cur = {}, [], None
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        if not st:
            continue
        m = re.match(r"(\w+)\s+([|}o]{2})(--|\.\.)([|{o]{2})\s+(\w+)\s*:\s*(.*)$", st)
        if m:
            rels.append((m.group(1), m.group(2), m.group(4), m.group(5), clean_label(m.group(6))))
            continue
        m = re.match(r"(\w+)\s*\{$", st)
        if m:
            cur = m.group(1)
            ents[cur] = []
            continue
        if st == "}":
            cur = None
            continue
        if cur:
            m = re.match(r"(\S+)\s+(\S+)(?:\s+([A-Z,]+))?(?:\s+\"(.*)\")?$", st)
            if m:
                ents[cur].append((m.group(1), m.group(2), m.group(3) or "", m.group(4) or ""))
    return ents, rels


def crow(ax, p, d, kind):
    """Draw a crow's-foot end symbol at point p; d points from the line towards the entity."""
    L = math.hypot(*d) or 1
    ux, uy = d[0] / L, d[1] / L
    px, py = -uy, ux
    c = EDGE_COLOR

    def bar(t):
        q = (p[0] - ux * t, p[1] - uy * t)
        ax.plot([q[0] - px * 6, q[0] + px * 6], [q[1] - py * 6, q[1] + py * 6], color=c, lw=1.1, zorder=5)

    def circle(t):
        q = (p[0] - ux * t, p[1] - uy * t)
        ax.add_patch(patches.Circle(q, 3.6, fc="white", ec=c, lw=1.1, zorder=6))

    def foot():
        q = (p[0] - ux * 11, p[1] - uy * 11)
        for s in (-1, 0, 1):
            ax.plot([q[0], p[0] + px * 6 * s], [q[1], p[1] + py * 6 * s], color=c, lw=1.1, zorder=5)

    k = kind.replace("}", "{")
    if k in ("||",):
        bar(5); bar(10)
    elif k in ("|o", "o|"):
        bar(5); circle(15)
    elif k in ("|{", "{|"):
        foot(); bar(14)
    elif k in ("o{", "{o"):
        foot(); circle(16)


def render_er(code: str, name: str, detail: bool):
    ents, rels = parse_er(code)
    fig, ax = plt.subplots()
    font = 8.6
    boxes = {}
    colw = 262 if detail else 228
    rowh = 232 if detail else 124
    for ename, attrs in ents.items():
        shown = attrs if detail else [a for a in attrs if a[2]]
        rows = [(a[1], a[0], a[2]) for a in shown]
        w = max([text_size(ename, 9.5, "bold")[0] + 20] + [text_size(f"{n}  {t}  {k}", font)[0] + 26 for t, n, k in rows])
        w = max(w, 170 if detail else 150)
        hh, rh = 20, 13.2
        h = hh + rh * len(rows) + 6
        c, r = ER_GRID[ename]
        cx, cy = c * colw, r * rowh
        boxes[ename] = (cx - w / 2, cy - h / 2, w, h)
    # relationships first (under boxes)
    seen = {}
    for a, ca, cb, b, lab in rels:
        ax0, ay0, aw, ah = boxes[a]
        bx0, by0, bw, bh = boxes[b]
        A = Node(a, "", "rect", aw, ah, ax0 + aw / 2, ay0 + ah / 2)
        B = Node(b, "", "rect", bw, bh, bx0 + bw / 2, by0 + bh / 2)
        if a == b:  # self relationship drawn on the left side
            x = ax0
            y = ay0 + 30
            ax.plot([x, x - 28, x - 28, x], [y, y, y + 28, y + 28], color=EDGE_COLOR, lw=1.1, zorder=2)
            crow(ax, (x, y), (1, 0), ca)
            crow(ax, (x, y + 28), (1, 0), cb)
            ax.text(x - 32, y + 14, lab, fontsize=7.8, fontstyle="italic", va="center", ha="right", zorder=6,
                    bbox=dict(fc="white", ec="none", pad=1))
            continue
        k = tuple(sorted((a, b)))
        seen[k] = seen.get(k, 0) + 1
        mids = [(c * colw, r * rowh) for c, r in ER_WAYPOINTS.get((a, b), [])]
        pa = boundary(A, mids[0] if mids else (B.x, B.y))
        pb = boundary(B, mids[-1] if mids else (A.x, A.y))
        line = [pa] + mids + [pb]
        ax.plot([q[0] for q in line], [q[1] for q in line], color=EDGE_COLOR, lw=1.05, zorder=2)
        crow(ax, pa, (pa[0] - line[1][0], pa[1] - line[1][1]), ca)
        crow(ax, pb, (pb[0] - line[-2][0], pb[1] - line[-2][1]), cb)
        mid = point_along(line, ER_LABEL_FRAC.get((a, b), 0.5))
        ax.text(mid[0], mid[1], lab, fontsize=7.8, fontstyle="italic", ha="center", va="center", zorder=6,
                bbox=dict(fc="white", ec="none", pad=1))
    for ename, (x0, y0, w, h) in boxes.items():
        attrs = ents[ename] if detail else [a for a in ents[ename] if a[2]]
        ax.add_patch(patches.Rectangle((x0, y0), w, h, fc="white", ec="#3B5B8C", lw=1.2, zorder=3))
        ax.add_patch(patches.Rectangle((x0, y0), w, 20, fc="#3B5B8C", ec="#3B5B8C", lw=1.2, zorder=3.1))
        ax.text(x0 + w / 2, y0 + 10, ename, color="white", fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=4)
        yy = y0 + 20 + 9.6
        for t, n, k, _ in attrs:
            ax.text(x0 + 7, yy, n, fontsize=font, va="center", zorder=4, fontweight="bold" if "PK" in k else "normal")
            ax.text(x0 + w - 7, yy, (k + "  " if k else "") + t, fontsize=font - 0.6, va="center", ha="right", color="#555555", zorder=4)
            yy += 13.2
    xs = [b[0] - 60 for b in boxes.values()] + [b[0] + b[2] + 60 for b in boxes.values()]
    ys = [b[1] for b in boxes.values()] + [b[1] + b[3] for b in boxes.values()] + [-0.62 * rowh - 6]
    legend = "Crow's-foot notation:  ||  exactly one   ·   |o  zero or one   ·   |{  one or many   ·   o{  zero or many"
    if not detail:
        legend += "     (key columns only; full attributes in the detailed ERD)"
    ax.text(min(xs), max(ys) + 22, legend, fontsize=8.5, va="center", color="#333333")
    finish(fig, ax, (min(xs), min(ys), max(xs) - 60, max(ys) + 30), name)


# --------------------------------------------------------------------------------------
# class diagram
# --------------------------------------------------------------------------------------
CLASS_GRID = {
    "Report": (0, 0), "User": (0, 1.15), "AuditLog": (0, 2.3),
    "Dataset": (1.05, 0), "DatasetVersion": (1.05, 1.55), "ValidationRun": (0, 3.55), "ValidationIssue": (0, 4.85),
    "CleaningOperation": (1.05, 3.55),
    "ImputeOperation": (0.85, 5.0), "TypeCorrectionOperation": (1.75, 5.0), "StandardiseCategoryOperation": (2.85, 5.0),
    "OutlierActionOperation": (3.95, 5.0), "DeduplicateOperation": (4.85, 5.0),
    "FeatureSet": (2.25, 1.55), "FeatureDefinition": (2.25, 3.1),
    "TrainedModel": (3.35, 1.55), "ModelConfig": (3.35, 3.2), "PredictionRun": (4.4, 0.45), "PredictionResult": (4.4, 1.95),
}


def parse_class(code: str):
    classes, rels, cur = {}, [], None
    for raw in code.splitlines()[1:]:
        st = raw.strip()
        if not st or st.startswith("direction"):
            continue
        m = re.match(r"class\s+(\w+)\s*\{$", st)
        if m:
            cur = m.group(1)
            classes[cur] = {"stereo": "", "attrs": [], "methods": []}
            continue
        m = re.match(r"class\s+(\w+)$", st)
        if m:
            classes[m.group(1)] = {"stereo": "", "attrs": [], "methods": []}
            continue
        if st == "}":
            cur = None
            continue
        if cur:
            if st.startswith("<<"):
                classes[cur]["stereo"] = st.replace("<<", "«").replace(">>", "»")
            elif "(" in st:
                classes[cur]["methods"].append(st)
            else:
                classes[cur]["attrs"].append(st)
            continue
        m = re.match(r'(\w+)\s*(?:"([^"]*)")?\s*(<\|--|\*--|o--|-->|<--|--)\s*(?:"([^"]*)")?\s*(\w+)\s*(?::\s*(.*))?$', st)
        if m:
            rels.append({"a": m.group(1), "ma": m.group(2) or "", "op": m.group(3), "mb": m.group(4) or "", "b": m.group(5), "label": m.group(6) or ""})
    return classes, rels


def render_class(code: str, name: str):
    classes, rels = parse_class(code)
    fig, ax = plt.subplots()
    font = 8.6
    colw, rowh = 250, 150
    boxes = {}
    for cname, c in classes.items():
        lines_a, lines_m = c["attrs"], c["methods"]
        head = ([c["stereo"]] if c["stereo"] else []) + [cname]
        w = max([text_size(s, 9.5, "bold")[0] + 20 for s in head] + [text_size(s, font)[0] + 18 for s in lines_a + lines_m] + [120])
        hh = 16 * len(head) + 6
        h = hh + (12.5 * len(lines_a) + 6 if lines_a else 6) + (12.5 * len(lines_m) + 6 if lines_m else 0)
        cx, cy = CLASS_GRID[cname][0] * colw, CLASS_GRID[cname][1] * rowh
        boxes[cname] = (cx - w / 2, cy - h / 2, w, h, hh)
    for r in rels:
        a, b = r["a"], r["b"]
        ax0, ay0, aw, ah, _ = boxes[a]
        bx0, by0, bw, bh, _ = boxes[b]
        A = Node(a, "", "rect", aw, ah, ax0 + aw / 2, ay0 + ah / 2)
        B = Node(b, "", "rect", bw, bh, bx0 + bw / 2, by0 + bh / 2)
        if a == b:
            x, y = ax0 + aw, ay0 + 22
            ax.plot([x, x + 30, x + 30, x + 4], [y, y, y + 30, y + 30], color=EDGE_COLOR, lw=1, zorder=2)
            arrow_head(ax, (x, y + 30), (-1, 0), "open")
            ax.text(x + 34, y + 15, r["label"], fontsize=8, fontstyle="italic", va="center")
            ax.text(x + 4, y - 5, r["ma"], fontsize=8, va="bottom")
            ax.text(x + 4, y + 35, r["mb"], fontsize=8, va="top")
            continue
        pa = boundary(A, (B.x, B.y))
        pb = boundary(B, (A.x, A.y))
        ax.plot([pa[0], pb[0]], [pa[1], pb[1]], color=EDGE_COLOR, lw=1, zorder=2)
        op = r["op"]
        da = (pa[0] - pb[0], pa[1] - pb[1])
        db = (pb[0] - pa[0], pb[1] - pa[1])
        if op == "<|--":
            arrow_head(ax, pa, da, "triangle")
        elif op == "*--":
            arrow_head(ax, pa, da, "diamond_filled")
        elif op == "o--":
            arrow_head(ax, pa, da, "diamond_open")
        elif op == "-->":
            arrow_head(ax, pb, db, "open")
        elif op == "<--":
            arrow_head(ax, pa, da, "open")
        L = math.hypot(*db) or 1
        ux, uy = db[0] / L, db[1] / L
        for txt, p, sgn in ((r["ma"], pa, 1), (r["mb"], pb, -1)):
            if txt:
                q = (p[0] + ux * 16 * sgn - uy * 9, p[1] + uy * 16 * sgn + ux * 9)
                ax.text(q[0], q[1], txt, fontsize=8, ha="center", va="center", zorder=6, bbox=dict(fc="white", ec="none", pad=0.5))
        if r["label"]:
            mid = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
            ax.text(mid[0], mid[1], r["label"], fontsize=8, fontstyle="italic", ha="center", va="center", zorder=6, bbox=dict(fc="white", ec="none", pad=1))
    for cname, (x0, y0, w, h, hh) in boxes.items():
        c = classes[cname]
        ax.add_patch(patches.Rectangle((x0, y0), w, h, fc="#FFFDF5", ec="#7A5C12", lw=1.1, zorder=3))
        ax.add_patch(patches.Rectangle((x0, y0), w, hh, fc="#FFF1CC", ec="#7A5C12", lw=1.1, zorder=3.1))
        yy = y0 + 11
        if c["stereo"]:
            ax.text(x0 + w / 2, yy, c["stereo"], fontsize=8, ha="center", va="center", fontstyle="italic", zorder=4)
            yy += 16
        ax.text(x0 + w / 2, yy, cname, fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=4,
                fontstyle="italic" if c["stereo"] == "«abstract»" else "normal")
        yy = y0 + hh + 9
        for s in c["attrs"]:
            ax.text(x0 + 7, yy, s, fontsize=font, va="center", zorder=4)
            yy += 12.5
        if c["methods"]:
            sep = y0 + hh + (12.5 * len(c["attrs"]) + 6 if c["attrs"] else 6)
            ax.plot([x0, x0 + w], [sep, sep], color="#7A5C12", lw=0.9, zorder=4)
            yy = sep + 9
            for s in c["methods"]:
                ax.text(x0 + 7, yy, s, fontsize=font, va="center", zorder=4)
                yy += 12.5
    xs = [b[0] for b in boxes.values()] + [b[0] + b[2] for b in boxes.values()]
    ys = [b[1] for b in boxes.values()] + [b[1] + b[3] for b in boxes.values()]
    finish(fig, ax, (min(xs), min(ys), max(xs) + 70, max(ys)), name)


# --------------------------------------------------------------------------------------
# PlantUML use-case diagram
# --------------------------------------------------------------------------------------
def render_usecase(code: str, name: str):
    actors, ucs, links, incl = [], {}, [], []
    system = ""
    for raw in code.splitlines():
        st = raw.strip()
        m = re.match(r"actor\s+(\w+)", st)
        if m:
            actors.append(m.group(1))
            continue
        m = re.match(r'rectangle\s+"([^"]+)"', st)
        if m:
            system = m.group(1)
            continue
        m = re.match(r'usecase\s+"([^"]+)"\s+as\s+(\w+)', st)
        if m:
            ucs[m.group(2)] = m.group(1)
            continue
        m = re.match(r"(\w+)\s+-->\s+(\w+)$", st)
        if m:
            links.append((m.group(1), m.group(2)))
            continue
        m = re.match(r"(\w+)\s+\.\.>\s+(\w+)\s*:\s*(.*)$", st)
        if m:
            incl.append((m.group(1), m.group(2), m.group(3).replace("<<", "«").replace(">>", "»")))
    order = ["AUTH", "UC1", "UC2", "UC3", "UC4", "UC5", "UC6", "UC7", "UC8", "UC9", "UC10", "UC11", "UC12", "UC13", "UCA", "UCB"]
    order = [u for u in order if u in ucs] + [u for u in ucs if u not in order]
    fig, ax = plt.subplots()
    pos = {}
    y = 0
    for u in order:
        if u == "UCA":
            y += 16
        pos[u] = (0, y)
        y += 46
    ew = {u: text_size(wrap(ucs[u], 34), 9.5)[0] + 40 for u in ucs}
    maxw = max(ew.values())
    sys_x0 = -maxw / 2 - 50
    sys_x1 = maxw / 2 + 190
    sys_y0, sys_y1 = -60, y - 10
    ax.add_patch(patches.Rectangle((sys_x0, sys_y0), sys_x1 - sys_x0, sys_y1 - sys_y0, fc="#FAFBFD", ec="#3B5B8C", lw=1.3, zorder=0))
    ax.text((sys_x0 + sys_x1) / 2, sys_y0 + 16, system, ha="center", va="center", fontsize=11, fontweight="bold")
    apos = {}
    users = {a: [u for x_, u in links if x_ == a] for a in actors}
    for a in actors:
        ys = [pos[u][1] for u in users[a]]
        ay = sum(ys) / len(ys) if ys else 0
        ax_ = sys_x0 - 120 if a == actors[0] else sys_x1 + 120
        apos[a] = (ax_, ay)
    right = [a for a in actors if apos[a][0] > sys_x1]
    if len(right) == 2 and abs(apos[right[0]][1] - apos[right[1]][1]) < 160:
        apos[right[1]] = (apos[right[1]][0], apos[right[0]][1] + 170)
    for a, u in links:
        p, q = apos[a], pos[u]
        sgn = 1 if p[0] < q[0] else -1
        end = (q[0] - sgn * ew[u] / 2, q[1])
        ax.plot([p[0] + sgn * 18, end[0]], [p[1], end[1]], color="#555555", lw=0.85, zorder=1)
    for a_, b_, lab in incl:
        p, q = pos[a_], pos[b_]
        A = (p[0] + ew[a_] / 2 - 4, p[1])
        B = (q[0] + ew[b_] / 2 - 4, q[1])
        bulge = 26 + 0.35 * abs(B[1] - A[1])
        C = (max(A[0], B[0]) + bulge, (A[1] + B[1]) / 2)
        path = MPath([A, C, B], [MPath.MOVETO, MPath.CURVE3, MPath.CURVE3])
        ax.add_patch(patches.PathPatch(path, fc="none", ec="#7A4E12", lw=1, ls=(0, (3, 2.5)), zorder=2))
        arrow_head(ax, B, (B[0] - C[0], B[1] - C[1]), "open", color="#7A4E12", size=6)
        apex = (0.25 * A[0] + 0.5 * C[0] + 0.25 * B[0], 0.25 * A[1] + 0.5 * C[1] + 0.25 * B[1])
        ax.text(apex[0] + 4, apex[1], lab, fontsize=7.8, color="#7A4E12", va="center", ha="left", fontstyle="italic", zorder=6,
                bbox=dict(fc="#FAFBFD", ec="none", pad=0.6))
    for u, (x, y_) in pos.items():
        ax.add_patch(patches.Ellipse((x, y_), ew[u], 34, fc="#EAF1FB", ec="#3B5B8C", lw=1.1, zorder=3))
        ax.text(x, y_, wrap(ucs[u], 34), ha="center", va="center", fontsize=9.5, zorder=4)
    for a, (x, y_) in apos.items():
        ax.add_patch(patches.Circle((x, y_ - 26), 8, fc="white", ec="#222222", lw=1.2, zorder=3))
        ax.plot([x, x], [y_ - 18, y_ + 6], color="#222222", lw=1.2, zorder=3)
        ax.plot([x - 13, x + 13], [y_ - 10, y_ - 10], color="#222222", lw=1.2, zorder=3)
        ax.plot([x - 10, x, x + 10], [y_ + 22, y_ + 6, y_ + 22], color="#222222", lw=1.2, zorder=3)
        ax.text(x, y_ + 34, a, ha="center", va="center", fontsize=10.5, fontweight="bold", zorder=4)
    xs = [sys_x0 - 170, sys_x1 + 170]
    finish(fig, ax, (min(xs), sys_y0 - 10, max(xs), max(sys_y1, max(p[1] for p in apos.values()) + 50)), name)


# --------------------------------------------------------------------------------------
# per-diagram settings for flowcharts
# --------------------------------------------------------------------------------------
FLOW_SETTINGS = {
    "conceptual_framework": dict(font=9.2, wrap_at=46, grid={"colw": 230, "rowh": 92, "pos": {
        "T": (0, 0), "L": (0, 1.05), "I": (0, 2.15), "F": (0, 3.25),
        "G": (0, 4.7), "S": (0, 5.65), "P": (0, 6.6),
        "Q": (1.3, 2.9), "FE": (1.3, 4.3),
        "LR": (2.5, 2.9), "LG": (2.5, 4.3),
        "D": (4.0, 3.6), "Y": (3.25, 6.1), "U": (4.35, 6.1), "UNOBS": (1.85, 6.75)},
        "wp": {"G>T": [(-0.66, 4.7), (-0.66, 0)], "G>I": [(-0.6, 4.7), (-0.6, 2.15)], "G>F": [(-0.54, 4.7), (-0.54, 3.25)],
               "Y>LR": [(3.05, 3.6)], "FE>D": [(1.98, 3.6)]},
        "lf": {"G>T": 0.62, "Y>LR": 0.35}}),
    "dfd_level1": dict(font=9, wrap_at=24, label_font=7.6, grid={"colw": 215, "rowh": 76, "pos": {
        "AN": (0, 4.2), "VW": (0, 8.9), "AD": (0, 11.25),
        "P1": (1.35, 0), "P2": (1.35, 1.25), "P3": (1.35, 2.5), "P4": (1.35, 3.75), "P5": (1.35, 5.0),
        "P6": (1.35, 6.25), "P7": (1.35, 7.5), "P8": (1.35, 8.75), "P9": (1.35, 10.0), "P10": (1.35, 11.25),
        "D1": (2.6, 1.0), "D2": (0.3, 1.0), "D3": (3.65, 1.75), "D4": (3.65, 3.1), "D5": (2.9, 5.6),
        "D6": (3.65, 6.85), "D7": (2.95, 8.1), "D8": (2.95, 10.95), "D9": (2.02, 12.75)},
        "wp": {"D1>P8": [(2.3, 7.9)],
               "P1>D9": [(2.02, 0), (2.02, 12.2)], "P3>D9": [(2.02, 2.5), (2.02, 12.2)], "P6>D9": [(2.02, 6.25), (2.02, 12.2)],
               "P7>D9": [(2.02, 7.5), (2.02, 12.2)], "P9>D9": [(2.02, 10.0), (2.02, 12.2)],
               "D3>P9": [(4.45, 1.75), (4.45, 10.0)], "D4>P9": [(4.45, 3.1), (4.45, 10.0)], "D6>P9": [(4.45, 6.85), (4.45, 10.0)]},
        "lf": {"P1>D9": 0.93, "P3>D9": 0.93, "P6>D9": 0.93, "P7>D9": 0.93, "P9>D9": 0.93,
               "D3>P9": 0.9, "D4>P9": 0.9, "D6>P9": 0.9, "D1>P8": 0.55}}),
    "system_architecture": dict(font=9.2, wrap_at=60, grid={"colw": 190, "rowh": 62, "pos": {
        "User": (2.1, 0), "Pages": (2.1, 1.75), "Client": (2.1, 2.75),
        "Routers": (2.1, 4.55),
        "DSvc": (0, 6.35), "VSvc": (0, 7.15), "CSvc": (0, 7.95), "ESvc": (0, 8.75), "FSvc": (0, 9.55),
        "MSvc": (1, 6.35), "PSvc": (1, 7.15), "CmpSvc": (1, 7.95), "RSvc": (1, 8.75), "USvc": (1, 9.55),
        "Schema": (2.55, 6.35), "Checks": (2.55, 7.15), "Ops": (2.55, 7.95), "Stats": (3.5, 6.35), "Feat": (3.5, 7.15),
        "Models": (3.05, 8.75),
        "Jobs": (2.55, 10.75), "Repo": (1.05, 11.3),
        "PG": (0.45, 13.25), "FS": (2.15, 13.25)}}),
    "uml_component": dict(font=9, wrap_at=30, grid={"colw": 185, "rowh": 64, "pos": {
        "WebUI": (0, 0.9), "Charts": (0, 2.3), "ApiClient": (1, 2.3),
        "Gateway": (2.3, 2.3), "Auth": (2.3, 0.7),
        "DatasetC": (3.5, 5.0), "QualityC": (3.5, 3.6), "AnalyticsC": (4.6, 5.0), "MLC": (4.6, 3.6),
        "DecisionC": (4.6, 2.2), "ReportC": (3.5, 1.2), "JobC": (5.7, 3.6), "StoreC": (2.3, 6.3),
        "DB": (1.5, 7.9), "Files": (3.1, 7.9)}}),
}


def render_flow(code: str, name: str):
    g = parse_flowchart(code)
    st = dict(FLOW_SETTINGS.get(name, {}))
    if name in ("sitemap",):
        st.update(font=9.5, wrap_at=44, node_gap=12, layer_gap=60, direction="LR")
    if name == "functional_decomposition":
        st.update(direction="LR", node_gap=10, layer_gap=60)
    if name in ("data_science_workflow", "dataset_generation_pipeline", "as_is_process"):
        st.update(direction="TB", layer_gap=34, node_gap=40, wrap_at=40)
    if name == "system_workflow":
        st.update(direction="TB", layer_gap=40, node_gap=40, wrap_at=34)
    if name in ("dfd_context_level0",):
        st.update(grid={"colw": 300, "rowh": 120, "pos": {"AN": (0, 1), "SYS": (1.25, 1), "VW": (2.5, -0.15), "AD": (2.5, 2.2)}}, label_font=8, pair_offset=40)
    render_graph(g, name, **st)


def render(kind, code, name):
    first = code.strip().splitlines()[0].strip()
    if kind == "plantuml":
        return render_usecase(code, name)
    if first.startswith("flowchart") or first.startswith("graph"):
        return render_flow(code, name)
    if first.startswith("stateDiagram"):
        g = parse_state(code)
        return render_graph(g, name, font=9.5, wrap_at=30, layer_gap=50, node_gap=40)
    if first.startswith("sequenceDiagram"):
        return render_sequence(code, name)
    if first.startswith("gantt"):
        return render_gantt(code, name)
    if first.startswith("quadrantChart"):
        return render_quadrant(code, name)
    if first.startswith("erDiagram"):
        render_er(code, name, detail=False)
        return render_er(code, name + "_detailed", detail=True)
    if first.startswith("classDiagram"):
        return render_class(code, name)
    raise ValueError(f"unsupported diagram type: {first}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    cache = {}
    for src, idx, name in REGISTRY:
        path = ROOT / src
        if src not in cache:
            cache[src] = blocks_of(path)
        kind, code, cap = cache[src][idx - 1]
        ext = ".puml" if kind == "plantuml" else ".mmd"
        (OUT / f"{name}{ext}").write_text(code, encoding="utf-8")
        entry = {"name": name, "source_file": src, "block_index": idx, "source_kind": kind, "caption": cap,
                 "files": [f"{name}{ext}", f"{name}.png", f"{name}.svg", f"{name}.pdf"]}
        if "erDiagram" in code:
            entry["files"] += [f"{name}_detailed.png", f"{name}_detailed.svg", f"{name}_detailed.pdf"]
        manifest.append(entry)
        if a.only and a.only not in name:
            continue
        render(kind, code, name)
        print("rendered", name, flush=True)
    if not a.only:
        (OUT / "diagram_manifest.json").write_text(json.dumps({
            "renderer": "matplotlib (diagrams.py); nodes, edges and labels parsed from the approved Mermaid/PlantUML sources",
            "diagrams": manifest}, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
