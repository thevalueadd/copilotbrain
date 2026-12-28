#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_wheel.py - generator for the "Copilot Architectural Brain: the cheese wheel" A1 poster.

A cheese wheel is a segmented radial diagram, read from the centre outwards:

    centre   the User, the starting point of the map
    ring 1   the eight clusters
    ring 2   hubs, and nodes with no parent inside their cluster
    ring 3   what hangs off each hub

Sources of truth (re-read on every run; no node, edge, tag or logo pairing is retyped here):
    ../../index.html                              G (clusters), L (licence and status tags), N (nodes), E (edges),
                                                  LOGO (logo file and size per node), INT / INTT (integration types)
    ../../Microsoft_Copilot_Architecture_Map.md   the brain notes: the date printed in the footer
    ../../logos/                                  logo files, embedded into the SVG

Outputs (this folder only):
    Copilot_Brain_Cheese_Wheel_A1.svg            self-contained SVG: logos and font subsets embedded, no scripts,
                                                  no external references
    Copilot_Brain_Cheese_Wheel_A1.pdf            A1 portrait, vector (rsvg-convert)
    Copilot_Brain_Cheese_Wheel_preview.png       2400 px on the long edge

Usage:
    python3 build_wheel.py            build everything and run the data checks
    python3 build_wheel.py --check    also run the geometry checks (text overflowing its segment, overlaps) and read
                                      the text back out of the PDF; exit code 1 on any problem
    python3 build_wheel.py --svg-only write the SVG only
    python3 build_wheel.py --tree     print the derived hierarchy

A new edition: change VERSION / EDITION / BUILT_WITH below and run again. Everything else follows the sources.

How the hierarchy is derived (section 3)
    A node's parent is the node in the same cluster that links to it (an edge parent>node in E); where several do,
    the one with the most links wins. A node that is somebody's parent is a hub. Hubs and nodes with no in-cluster
    parent sit in ring 2; every other node sits in ring 3, under its parent. The User is the centre and the one
    node with no links at all (Enterprise Data Protection) is drawn as a shield beside the wheel.

How licensing is shown (section 10)
    Every cell ends in a cap at its outer edge: one colour and letter per licence tag, all of them where a node
    has two or three. The cell is tinted with its first tag. Colour means licence and nothing else on this poster;
    clusters are told apart by position and name.

Units: the SVG viewBox is 5940 x 8410, so 10 units = 1 mm and 1 pt = 3.5278 units.
"""
from __future__ import annotations

import argparse
import ast
import base64
import collections
import html
import io
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
#  1. EDITION STAMP AND PATHS
# ─────────────────────────────────────────────────────────────────────────────
VERSION = "1.0"
EDITION = "December 2026"
BUILT_WITH = "Claude Fable 5.2"

BRAIN_NAME = "Copilot Architectural Brain"
TITLE_TAIL = ": the cheese wheel"
TITLE = BRAIN_NAME + TITLE_TAIL
SUBTITLE = "Microsoft AI in one wheel: Copilot first, plus Foundry. Read it from the centre outwards."
STAMP = f"Cheese wheel · Version {VERSION} · Edition: {EDITION} · Built with {BUILT_WITH}"
LICENCE_LINE = ("CC BY 4.0. Built from the Copilot Architectural Brain by Alex. Microsoft logos and product names "
                "are trademarks of Microsoft and are not covered by this licence.")
DISCLAIMER = "An independent community project, not affiliated with or endorsed by Microsoft."
SOURCE_LINE = ("Source of truth: the Copilot Architectural Brain notes, {date}. "
               "For how everything connects, see the interactive map.")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC_HTML = ROOT / "map" / "index.html"
SRC_MD = ROOT / "brain" / "Microsoft_Copilot_Architecture_Map.md"
LOGO_DIR = ROOT / "map" / "logos"
OUT_SVG = HERE / "Copilot_Brain_Cheese_Wheel_A1.svg"
OUT_PDF = HERE / "Copilot_Brain_Cheese_Wheel_A1.pdf"
OUT_PNG = HERE / "Copilot_Brain_Cheese_Wheel_preview.png"

U = 10.0                      # units per millimetre
PW, PH = 594 * U, 841 * U     # A1 portrait


def mm(v: float) -> float:
    return v * U


def pt(v: float) -> float:
    return v * 25.4 / 72.0 * U


# ═════════════════════════════════════════════════════════════════════════════
#  2. SOURCE DATA
# ═════════════════════════════════════════════════════════════════════════════
def load_graph(path: Path):
    """Parse G, L, N, E, LOGO, ORD, GORD, INT and INTT out of the page script of index.html."""
    js = path.read_text(encoding="utf-8").split("<script>")[-1].split("</script>")[0]

    def block(start: str, end: str) -> str:
        return js.split(start, 1)[1].split(end, 1)[0]

    pair = r"(\w+):\['([^']*)','([^']*)'\]"
    G = {k: {"n": n, "c": c} for k, n, c in re.findall(r"(\w+):\{n:'([^']*)',c:'([^']*)'\}", block("const G={", "};"))}
    L = {k: (n, c) for k, n, c in re.findall(pair, block("const L={", "};"))}
    N = []
    for r in ast.literal_eval("[" + block("const N=[", "].map(") + "]"):
        r = list(r) + [0] * (6 - len(r))
        N.append({"id": r[0], "g": r[1], "d": r[2], "lic": list(r[3]) if r[3] else [],
                  "res": r[4] or "", "planned": bool(r[5])})
    E = []
    for s in block("const E=`", "`").split("|"):
        a, b = s.rstrip("*").split(">")
        E.append((a, b, s.endswith("*")))
    LOGO = json.loads(block("const LOGO=", ",LS="))
    ORD = ast.literal_eval(block("const ORD=", ";"))
    GORD = ast.literal_eval(block("const GORD=", ";"))
    INTT = {k: (n, c) for k, n, c in re.findall(pair, block("const INTT={", "};"))}
    INT = ast.literal_eval("{" + block("const INT={", "};") + "}")
    return G, L, N, E, LOGO, ORD, GORD, INT, INTT


G, L, N, E, LOGO, ORD, GORD, INT, INTT = load_graph(SRC_HTML)
NODE = {n["id"]: n for n in N}
IDX = {n["id"]: i for i, n in enumerate(N)}
assert len(NODE) == len(N), "duplicate node id in index.html"
for _a, _b, _t in E:
    assert _a in NODE and _b in NODE, f"edge names an unknown node: {_a}>{_b}"
_nb = collections.defaultdict(set)
for _a, _b, _t in E:
    _nb[_a].add(_b)
    _nb[_b].add(_a)
LINKS = {n["id"]: len(_nb[n["id"]]) for n in N}       # the map's own count: distinct neighbours

BRAIN = SRC_MD.read_text(encoding="utf-8")
_m = re.search(r"^Last updated:\s*(\d{1,2} \w+ \d{4})", BRAIN, flags=re.M)
NOTES_DATE = _m.group(1) if _m else EDITION
FOOTER = [LICENCE_LINE, DISCLAIMER, SOURCE_LINE.format(date=NOTES_DATE)]

CORE = "core"
USER = next(n["id"] for n in N if n["g"] == CORE)
assert sum(1 for n in N if n["g"] == CORE) == 1, "the core cluster must hold the User and nothing else"
CLUSTERS = [g for g in GORD if g in G and g != CORE]
assert set(CLUSTERS) == set(G) - {CORE}, "cluster order (GORD) does not cover G"

# ═════════════════════════════════════════════════════════════════════════════
#  3. THE HIERARCHY, DERIVED FROM THE EDGES
# ═════════════════════════════════════════════════════════════════════════════
# Nodes with no links at all stand outside the wheel. Alex's rule: Enterprise Data Protection is the only one.
EDP = "Enterprise Data Protection"
ISLANDS = [n["id"] for n in N if LINKS[n["id"]] == 0 and n["g"] != CORE]
WHEEL = [n["id"] for n in N if n["g"] != CORE and n["id"] not in ISLANDS]

PARENT: dict[str, str] = {}
for _n in WHEEL:
    _c = [a for a, b, _t in E if b == _n and NODE[a]["g"] == NODE[_n]["g"]]
    if _c:
        PARENT[_n] = max(_c, key=lambda a: (LINKS[a], -IDX[a]))      # most links; ties: first in the map
HUBS = set(PARENT.values())                                           # a hub is somebody's parent
RING2 = [n for n in WHEEL if n in HUBS or n not in PARENT]            # hubs, and nodes with no in-cluster parent
RING3 = [n for n in WHEEL if n not in HUBS and n in PARENT]           # everything else, under its parent
LEAVES = {h: [n for n in RING3 if PARENT[n] == h] for h in RING2}     # what hangs off each ring-2 node


def ring2_order(g: str) -> list[str]:
    """Ring-2 nodes of a cluster in the map's own order, each sub-hub placed straight after its parent hub.
    A parent listed after its child in the map is a satellite pointing at a hub, so it does not pull the hub."""
    r2 = [n for n in RING2 if NODE[n]["g"] == g]
    up = {h: (PARENT.get(h) if PARENT.get(h) in r2 and IDX[PARENT[h]] < IDX[h] else None) for h in r2}
    out: list[str] = []

    def visit(h):
        out.append(h)
        for k in r2:
            if up[k] == h:
                visit(k)

    for h in r2:
        if up[h] is None:
            visit(h)
    assert sorted(out) == sorted(r2)
    return out


# ═════════════════════════════════════════════════════════════════════════════
#  4. PRESENTATION RULES (no facts are added; wording comes from the sources)
# ═════════════════════════════════════════════════════════════════════════════
# Ring-1 names: the map's cluster names, three of them in the fuller form used on the poster.
CLUSTER_LABEL = {k: G[k]["n"] for k in CLUSTERS}
CLUSTER_LABEL.update({"m365": "Copilot in Microsoft 365 apps", "studio": "Copilot Studio and Power Platform",
                      "data": "Data sources and Microsoft IQ"})

# The five licence tags (Alex's rule: shown on every node). One hue family each, the same families as the
# interactive map. Blue, yellow, red and aqua were checked pair by pair for colour-vision deficiency (simulated
# protanopia and deuteranopia: worst pair 10.2 in OKLab x 100, target 8) and for normal vision (worst pair 21.8,
# floor 15). The slate of 'separate licence' is a neutral on purpose. Yellow and aqua are weak against white,
# so no cap relies on colour alone: each one carries its letter.
LIC = {
    "m365":    {"hex": "#257DE0", "on": "#FFFFFF", "letter": "M", "note": "Microsoft 365 Copilot (Premium) licence"},
    "credits": {"hex": "#F2A600", "on": "#0B0B0B", "letter": "C", "note": "billed through Copilot credits"},
    "foundry": {"hex": "#EC4647", "on": "#FFFFFF", "letter": "A", "note": "Foundry models, billed per token"},
    "chat":    {"hex": "#00B894", "on": "#0B0B0B", "letter": "B", "note": "Copilot Chat on the basic tier"},
    "sep":     {"hex": "#4B5563", "on": "#FFFFFF", "letter": "S", "note": "needs its own product licence"},
}
LIC_KEYS = [k for k in ORD if k in LIC] + [k for k in LIC if k not in ORD]      # the map's licence-view order
# Status and requirement tags, drawn as small outlined tags. Microsoft IQ is not drawn: it marks exactly the
# nodes whose names end in IQ.
STATUS = {"cpc": "Copilot+ PC", "frontier": "Frontier", "preview": "Private preview", "us": "US only"}
UNDRAWN_TAGS = {"miq"}
for _n in N:
    for _t in _n["lic"]:
        assert _t in LIC or _t in STATUS or _t in UNDRAWN_TAGS, f"tag {_t} on {_n['id']} has no drawing rule"
    assert all(t in L for t in _n["lic"]), f"unknown tag on {_n['id']}"
NO_TAG = "No licence tag"
TO_BUILD = "To build"          # the map's own words for a planned node
SHOW_INTEGRATION = True        # the integration lens (INT / INTT): a tag on each of its nodes and a list in the key

# Alex's rule: no specific premium model is named anywhere. The check fails if one gets through.
MODEL_NAME_PATTERNS = [r"Mistral Large", r"\bLarge \d", r"\bMAI[ -]\w", r"\bGPT\b", r"GPT-?\d", r"\bo\d(-(mini|preview|pro))?\b",
                       r"Claude", r"\bSonnet\b", r"\bOpus\b", r"\bHaiku\b", r"\bFable\b", r"\bMythos\b", r"Grok[ -]?\d",
                       r"\bPhi-?\d", r"\bGemini\b", r"DeepSeek[- ][RV]\d", r"\bCodex\b", r"Llama[ -]?\d", r"Command R",
                       r"\bFLUX\b", r"Stable Diffusion", r"\bSora\b", r"DALL", r"Whisper", r"Codestral", r"Pixtral"]

NBSP = "\u00a0"
_KEEP = [r"(Microsoft) (365)", r"(Agent) (365)", r"(Dynamics) (365)", r"(Windows) (11)", r"(Copilot\+) (PC)",
         r"(Work|Web|Fabric|Foundry|Microsoft) (IQ)", r"(M365) (Copilot)", r"(M365) (Apps)", r"(AI) (FinOps)",
         r"(Credits:) (\w+)", r"(Agents) (\(Studio\))", r"(Copilot) (\(channel\))", r"(Hugging) (Face)",
         r"(Stability|Mistral) (AI)", r"(xAI) (Grok)", r"(Black) (Forest)", r"(Forest) (Labs)"]


def keep(text: str) -> str:
    """Join the words that must stay on one line."""
    for pat in _KEEP:
        text = re.sub(pat, lambda m: m.group(1) + NBSP + m.group(2), text)
    return text


# ═════════════════════════════════════════════════════════════════════════════
#  5. FONTS AND TEXT MEASUREMENT
# ═════════════════════════════════════════════════════════════════════════════
FONT_DIRS = ["/usr/share/fonts", "/usr/local/share/fonts", str(Path.home() / ".fonts"),
             str(Path.home() / ".local/share/fonts"), "/Library/Fonts", str(Path.home() / "Library/Fonts"),
             "C:/Windows/Fonts"]
FONT_FILES = {
    ("Inter", 400): "Inter-Regular.otf", ("Inter", 500): "Inter-Medium.otf", ("Inter", 600): "Inter-SemiBold.otf",
    ("Inter", 700): "Inter-Bold.otf", ("Inter", 800): "Inter-ExtraBold.otf",
    ("Inter Display", 500): "InterDisplay-Medium.otf", ("Inter Display", 600): "InterDisplay-SemiBold.otf",
    ("Inter Display", 700): "InterDisplay-Bold.otf", ("Inter Display", 800): "InterDisplay-ExtraBold.otf",
}
FONT_STACK = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_STACK_DISPLAY = "'Inter Display', Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
CAP = 1490 / 2048        # Inter cap height / em
ASC = 0.76               # top of ascenders above the baseline, em (ink)
DESC = 0.22              # bottom of descenders below the baseline, em (ink)
_DESCENDERS = set("gjpqyQ()[],;/")


class Fonts:
    def __init__(self):
        from PIL import ImageFont, features
        index = {}
        for d in FONT_DIRS:
            p = Path(d)
            if p.is_dir():
                for ext in ("*.otf", "*.ttf"):
                    for f in p.rglob(ext):
                        index.setdefault(f.name, f)
        raqm = features.check("raqm")
        engine = ImageFont.Layout.RAQM if raqm else ImageFont.Layout.BASIC
        self.shaper = "raqm" if raqm else "basic"
        self.faces, self.paths = {}, {}
        missing = [name for name in FONT_FILES.values() if name not in index]
        if missing:
            raise SystemExit("Inter font files not found: " + ", ".join(missing) +
                             "\nInstall Inter 4 (rsms.me/inter); the layout is measured with it.")
        for key, name in FONT_FILES.items():
            self.faces[key] = ImageFont.truetype(str(index[name]), 1000, layout_engine=engine)
            self.paths[key] = index[name]
        self._cache = {}

    def width(self, text: str, family: str, weight: int, size: float, ls: float = 0.0) -> float:
        key = (text, family, weight)
        w = self._cache.get(key)
        if w is None:
            w = self._cache[key] = self.faces[(family, weight)].getlength(text)
        return w * size / 1000.0 + ls * len(text)


FONTS = Fonts()


class Style:
    __slots__ = ("name", "size", "weight", "fill", "ls", "family", "lh", "caps")

    def __init__(self, name, size, weight, fill, ls_em, family, lh_ratio, caps):
        self.name, self.size, self.weight, self.fill = name, size, weight, fill
        self.ls = ls_em * size
        self.family, self.lh, self.caps = family, lh_ratio * size, caps

    def css(self) -> str:
        s = f".{self.name}{{font-size:{n2(self.size)}px;font-weight:{self.weight};fill:{self.fill}"
        if self.ls:
            s += f";letter-spacing:{n2(self.ls)}px"
        if self.family != "Inter":
            s += f";font-family:{FONT_STACK_DISPLAY}"
        return s + "}"


def shown(text: str, st: Style) -> str:
    return text.upper() if st.caps else text


def tw(text: str, st: Style) -> float:
    """Advance width of a string, as drawn (upper-cased where the style says so), letter-spacing included."""
    return FONTS.width(shown(text, st), st.family, st.weight, st.size, st.ls)


def vis(text: str, st: Style) -> float:
    """Visible width: the advance without the trailing letter-space."""
    w = tw(text, st)
    return w - st.ls if st.ls > 0 and text else w


def ink_dn(text: str, st: Style) -> float:
    """How far the ink reaches below the baseline."""
    return (DESC if (set(shown(text, st)) & _DESCENDERS) else 0.02) * st.size


def split2(text: str, st: Style) -> tuple[str, str] | None:
    """The two-line split of a name with the shortest longer line (kept words stay together)."""
    words = keep(text).split(" ")
    if len(words) < 2:
        return None
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        score = max(vis(a, st), vis(b, st))
        if best is None or score < best[0] - 1e-6:
            best = (score, a, b)
    return best[1], best[2]


# ═════════════════════════════════════════════════════════════════════════════
#  6. PALETTE, STYLES AND METRICS
# ═════════════════════════════════════════════════════════════════════════════
INK = "#0D1626"
NAVY = "#0F2347"
CORE_FILL = "#0B1D3F"
RING1_FILL = "#1A3768"
TEXT = "#243347"
MUTED = "#56667A"
RULE = "#BAC4D0"
RULE_L = "#DADFE6"
PAGE = "#FFFFFF"
HOLLOW_EDGE = "#93A0B1"
SHIELD = "#17803D"
SHIELD_DARK = "#0F5A2B"
SHIELD_TINT = "#E9F5ED"
HUB_MIX, LEAF_MIX = 0.25, 0.115      # how much of the licence colour goes into a cell's tint
MIN_PT = 7.0

ST: dict[str, Style] = {}


def mix(hexcol: str, a: float) -> str:
    """A tint: the colour mixed into white by the share a."""
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02X}{:02X}{:02X}".format(*(round(255 - (255 - c) * a) for c in (r, g, b)))


def build_styles():
    ST.clear()

    def add(name, size, weight=400, fill=TEXT, ls=0.0, fam="Inter", lh=1.3, caps=False):
        assert size >= MIN_PT - 1e-9, f"style {name} is below {MIN_PT} pt"
        ST[name] = Style(name, pt(size), weight, fill, ls, fam, lh, caps)

    # header and footer
    add("title", 72, 800, NAVY, -0.022, "Inter Display", 1.0)
    add("title_l", 72, 500, MUTED, -0.022, "Inter Display", 1.0)
    add("subtitle", 16.5, 500, TEXT, -0.004, "Inter Display", 1.2)
    add("stamp", 10.0, 700, NAVY, 0.0, lh=1.0)
    add("foot", 9.4, 400, TEXT, lh=1.45)
    add("foot_b", 9.4, 700, INK, lh=1.45)
    # panels
    add("h", 9.8, 800, NAVY, 0.09, lh=1.3, caps=True)
    add("body", 11.0, 400, TEXT, lh=1.36)
    add("body_b", 11.0, 700, INK, lh=1.36)
    add("small", 9.4, 400, MUTED, lh=1.34)
    add("small_b", 9.4, 700, TEXT, lh=1.34)
    add("num", 11.0, 600, INK, lh=1.36)
    add("edp_t", 22, 800, SHIELD_DARK, -0.014, "Inter Display", 1.08)
    add("edp", 12.0, 400, TEXT, lh=1.42)
    add("fig", 31, 800, INK, -0.018, "Inter Display", 1.0)
    add("fig_s", 11.0, 500, TEXT, lh=1.36)
    # the wheel
    add("core_t", 15.0, 800, "#FFFFFF", 0.11, "Inter Display", 1.0, caps=True)
    add("core_s", 9.0, 700, "#B9C8E2", 0.14, lh=1.0, caps=True)
    add("core_u", 19, 800, CORE_FILL, -0.01, "Inter Display", 1.0)
    add("cluster", 16.5, 700, "#FFFFFF", 0.0, "Inter Display", 1.14)
    add("hub_l", 17.0, 700, INK, -0.008, lh=1.1)       # the wide hubs
    add("hub", 14.5, 700, INK, -0.006, lh=1.12)
    add("leaf", 13.0, 600, INK, -0.002, lh=1.12)
    add("pill", 7.0, 700, INK, 0.045, lh=1.0, caps=True)
    add("pill_w", 7.0, 700, "#FFFFFF", 0.045, lh=1.0, caps=True)
    add("ipill", 7.2, 600, TEXT, 0.0, lh=1.0)
    add("capl", 7.4, 800, "#FFFFFF", 0.0, lh=1.0)


# ═════════════════════════════════════════════════════════════════════════════
#  7. GEOMETRY OF THE WHEEL
# ═════════════════════════════════════════════════════════════════════════════
MARGIN = mm(11.0)                         # page margin; the wheel runs from margin to margin
R_OUT = (PW - 2 * MARGIN) / 2             # outer radius
WCX = PW / 2
WHEEL_TOP = mm(88.0)
WCY = WHEEL_TOP + R_OUT
R_CORE = mm(74.0)                         # the centre
R1_IN, R1_OUT = mm(77.0), mm(122.0)       # ring 1: clusters
R2_IN, R2_OUT = mm(124.8), mm(203.0)      # ring 2: hubs and stand-alone nodes
R3_IN = mm(204.5)                         # ring 3: what hangs off a hub (out to R_OUT)
CAP_HUB, CAP_RIM = mm(4.7), mm(6.3)       # licence caps
GAP_LEAF, GAP_HUB, GAP_CLUSTER = mm(0.75), mm(1.5), mm(3.4)     # white gaps (constant width)
RAD1, RAD2, RAD3 = mm(3.2), mm(1.7), mm(1.3)                    # corner radii per ring
PAD_IN, PAD_OUT, PAD_SIDE = mm(2.8), mm(1.8), mm(0.95)          # room between a cell's edge and its content
PILL_H, PILL_PX, ATOM_GAP = mm(3.5), mm(1.15), mm(1.5)
ROW_GAP = mm(0.75)
LOGO_SIZE = {"Large": mm(18.0), "Medium": mm(13.0), "Small": mm(8.2)}
LOGO_MIN = {"Large": mm(15.0), "Medium": mm(11.0), "Small": mm(6.5)}
LARGE_LOGO_SLOTS = 2.5                    # a cell that carries a large logo is at least this many slots wide
CURVE_MIN_SLOTS = 4.0                     # ring-2 cells this wide are the wide hubs: larger type, and a curved label
                                          # where they sit near the top or bottom of the wheel
LEAF_DEPTH = mm(50.0)                     # ring-3 labels are kept this short where they can be (long names wrap)


def n2(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(s) -> str:
    return html.escape(str(s), quote=True).replace(NBSP, "&#160;")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def pol(r: float, psi: float) -> tuple[float, float]:
    """Page point at radius r and wheel angle psi (degrees, clockwise from 12 o'clock)."""
    a = math.radians(psi - 90.0)
    return WCX + r * math.cos(a), WCY + r * math.sin(a)


def _edge(psi: float, d: float, r: float, side: int) -> float:
    """Angle at radius r of the cell edge that runs parallel to the ray psi, d inside it."""
    return psi + side * math.degrees(math.asin(min(1.0, d / r))) if d else psi


def _along(p, q, dist):
    L_ = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
    return p[0] + (q[0] - p[0]) * dist / L_, p[1] + (q[1] - p[1]) * dist / L_


def sector_path(r0, r1, p0, p1, d0=0.0, d1=0.0, rad=(0.0, 0.0, 0.0, 0.0)) -> str:
    """Annular sector between radii r0 < r1 and wheel angles p0 < p1, its two sides pulled in by d0 and d1
    (constant width, so the white gaps between cells have parallel sides). rad: corner radii in the order
    inner-start, outer-start, outer-end, inner-end; corners are rounded with a quadratic curve."""
    a_in0, a_out0 = _edge(p0, d0, r0, +1), _edge(p0, d0, r1, +1)
    a_in1, a_out1 = _edge(p1, d1, r0, -1), _edge(p1, d1, r1, -1)
    A, B, C, D = pol(r0, a_in0), pol(r1, a_out0), pol(r1, a_out1), pol(r0, a_in1)
    side = math.hypot(B[0] - A[0], B[1] - A[1])
    arc_o = math.radians(a_out1 - a_out0) * r1
    arc_i = math.radians(a_in1 - a_in0) * r0
    ra, rb, rc, rd = rad
    ra = max(0.0, min(ra, side * 0.45, arc_i * 0.45))
    rd = max(0.0, min(rd, side * 0.45, arc_i * 0.45))
    rb = max(0.0, min(rb, side * 0.45, arc_o * 0.45))
    rc = max(0.0, min(rc, side * 0.45, arc_o * 0.45))
    f = lambda p: f"{n2(p[0])} {n2(p[1])}"
    big_o = 1 if (a_out1 - a_out0) > 180 else 0
    big_i = 1 if (a_in1 - a_in0) > 180 else 0
    start = _along(A, B, ra)
    d = [f"M{f(start)}", f"L{f(_along(B, A, rb))}"]
    if rb:
        d.append(f"Q{f(B)} {f(pol(r1, a_out0 + math.degrees(rb / r1)))}")
    d.append(f"A{n2(r1)} {n2(r1)} 0 {big_o} 1 {f(pol(r1, a_out1 - math.degrees(rc / r1)))}")
    if rc:
        d.append(f"Q{f(C)} {f(_along(C, D, rc))}")
    d.append(f"L{f(_along(D, C, rd))}")
    if rd:
        d.append(f"Q{f(D)} {f(pol(r0, a_in1 - math.degrees(rd / r0)))}")
    d.append(f"A{n2(r0)} {n2(r0)} 0 {big_i} 0 {f(pol(r0, a_in0 + math.degrees(ra / r0)))}")
    if ra:
        d.append(f"Q{f(A)} {f(start)}")
    return "".join(d) + "Z"


class Cell:
    """One cell of the wheel: an annular sector with inset sides, and the frame its content is laid out in.
    Frame: u runs outwards along the cell's centre ray, t across it (clockwise positive)."""

    def __init__(self, nid, kind, p0, p1, r0, r1, d0, d1, cap=0.0):
        self.nid, self.kind = nid, kind
        self.p0, self.p1, self.r0, self.r1, self.d0, self.d1, self.cap = p0, p1, r0, r1, d0, d1, cap
        self.mid = (p0 + p1) / 2.0
        a = math.radians(self.mid)
        self.er = (math.sin(a), -math.cos(a))
        self.et = (math.cos(a), math.sin(a))
        self.right = (self.mid % 360.0) < 180.0           # content reads outwards on the right half
        half = math.radians((p1 - p0) / 2.0)
        self.k = math.tan(half)
        self.c = (d0 + d1) / (2.0 * math.cos(half))
        self.t0 = (d0 - d1) / (2.0 * math.cos(half))      # centre line of the cell, off its bisector
        self.slots = 0.0

    def hw(self, u: float) -> float:
        """Half the width of the cell at radius u (measured across the centre line)."""
        return u * self.k - self.c

    def umin(self, ext: float) -> float:
        """Smallest radius at which the cell is at least 2 x ext wide."""
        return (ext + self.c) / self.k

    def page(self, u: float, t: float) -> tuple[float, float]:
        return WCX + u * self.er[0] + t * self.et[0], WCY + u * self.er[1] + t * self.et[1]

    def local(self, x: float, y: float) -> tuple[float, float]:
        dx, dy = x - WCX, y - WCY
        return dx * self.er[0] + dy * self.er[1], dx * self.et[0] + dy * self.et[1]

    def holds(self, pts, margin=0.0, r_lo=None, r_hi=None) -> bool:
        """True if every page point lies inside the cell, margin clear of its sides, between r_lo and r_hi."""
        r_lo = self.r0 if r_lo is None else r_lo
        r_hi = self.r1 if r_hi is None else r_hi
        for x, y in pts:
            u, t = self.local(x, y)
            rr = math.hypot(u, t)
            if rr < r_lo - 0.01 or rr > r_hi + 0.01 or u <= 0:
                return False
            if abs(t - self.t0) > self.hw(u) - margin + 0.01:
                return False
        return True

    def width_at(self, r: float) -> float:
        return 2.0 * self.hw(r)


# ═════════════════════════════════════════════════════════════════════════════
#  8. CANVAS: SVG FRAGMENTS PLUS EVERYTHING THE CHECKS NEED TO KNOW
# ═════════════════════════════════════════════════════════════════════════════
class Canvas:
    def __init__(self):
        self.parts: list[str] = []
        self.items: list[dict] = []       # every footprint: text line, glyph, tag, logo, cap letter
        self.cells: dict[str, Cell] = {}
        self.wedges: dict[str, Cell] = {}
        self.boxes: list[dict] = []       # panels beside the wheel
        self.placed = collections.Counter()
        self.capped: dict[str, list[str]] = {}
        self.glyphs = collections.defaultdict(set)
        self.problems: list[str] = []
        self.printed: list[str] = []      # every string put on the page
        self._grp = 0

    def add(self, s: str):
        self.parts.append(s)

    def grp(self) -> int:
        self._grp += 1
        return self._grp

    def note_glyphs(self, s: str, st: Style):
        self.glyphs[(st.family, st.weight)].update(s)

    def item(self, kind, poly, s="", st=None, owner=None, grp=None, zone=None, origin=None, angle=0.0, length=0.0, role=None):
        self.items.append({"kind": kind, "poly": poly, "s": s, "st": st.name if st else None, "owner": owner,
                           "grp": grp if grp is not None else self.grp(), "zone": zone,
                           "origin": origin, "angle": angle, "len": length, "role": role})

    # -- horizontal text on the page ----------------------------------------------
    def text(self, x, y, s, st: Style, anchor="start", fill=None, owner=None, grp=None, check=True) -> float:
        """One line of text with its baseline at y. Returns the advance width."""
        out = shown(s, st)
        w = vis(s, st)
        x0 = x if anchor == "start" else (x - w if anchor == "end" else x - w / 2.0)
        attr = f' style="fill:{fill}"' if fill else ""
        self.note_glyphs(out, st)
        self.parts.append(f'<text class="{st.name}" x="{n2(x0)}" y="{n2(y)}"{attr}>{esc(out)}</text>')
        self.printed.append(out)
        if check:
            up, dn = ASC * st.size, ink_dn(s, st)
            self.item("text", [(x0, y - up), (x0 + w, y - up), (x0 + w, y + dn), (x0, y + dn)], out, st, owner, grp,
                      origin=(x0, y), angle=0.0, length=w)
        return tw(s, st)


    def runs(self, x, y, runs, owner=None) -> float:
        """One line of text in several styles, as a single text element (the first style is the element's own,
        the others are spans placed at their measured start). Returns the advance width."""
        first = runs[0][1]
        frag, cx = [], x
        for i, (s, st) in enumerate(runs):
            out = shown(s, st)
            self.note_glyphs(out, st)
            w = vis(s, st)
            frag.append(esc(out) if i == 0 else f'<tspan class="{st.name}" x="{n2(cx)}">{esc(out)}</tspan>')
            up, dn = ASC * st.size, ink_dn(s, st)
            self.item("text", [(cx, y - up), (cx + w, y - up), (cx + w, y + dn), (cx, y + dn)], out, st, owner,
                      origin=(cx, y), angle=0.0, length=w)
            cx += tw(s, st)
        self.printed.append("".join(shown(s, st) for s, st in runs))
        self.parts.append(f'<text class="{first.name}" x="{n2(x)}" y="{n2(y)}">{"".join(frag)}</text>')
        return cx - x


CV: Canvas = None  # set in build()


def rot_poly(ox, oy, ang, x0, x1, y0, y1):
    """Corners of the rectangle [x0, x1] x [y0, y1] of a frame at (ox, oy) rotated by ang degrees (clockwise)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return [(ox + x * ca - y * sa, oy + x * sa + y * ca) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def rr(x, y, w, h, r) -> str:
    return f'x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}"'


# -- logos ---------------------------------------------------------------------
class LogoStore:
    """Loads each logo once and embeds it as a <symbol> (PNG as base64, SVG inlined with prefixed ids)."""

    def __init__(self):
        self.symbols: dict[str, tuple[str, float]] = {}   # file -> (symbol id, aspect w/h)
        self.defs: list[str] = []

    def get(self, file: str):
        if Path(file).name == "copilot.svg":
            raise SystemExit("svg/copilot.svg is the old Copilot design; the map must point at copilot-icon.png")
        if file not in self.symbols:
            sid = "lg-" + slug(Path(file).stem)
            path = LOGO_DIR / file
            aspect = self._png(sid, path) if path.suffix.lower() == ".png" else self._svg(sid, path)
            self.symbols[file] = (sid, aspect)
        return self.symbols[file]

    def _png(self, sid, path) -> float:
        from PIL import Image
        im = Image.open(path).convert("RGBA")
        bb = im.split()[-1].getbbox()
        if bb:
            im = im.crop(bb)                                 # trim transparent padding so sizes are comparable
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        w, h = im.size
        self.defs.append(f'<symbol id="{sid}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" '
                         f'href="data:image/png;base64,{b64}"/></symbol>')
        return w / h

    def _svg(self, sid, path) -> float:
        from lxml import etree
        root = etree.fromstring(path.read_bytes())
        ns = "{http://www.w3.org/2000/svg}"
        vb = root.get("viewBox") or f'0 0 {root.get("width")} {root.get("height")}'
        vx, vy, vw, vh = (float(v) for v in vb.replace(",", " ").split())
        rules = {}                                           # inline simple class rules, then drop <style>
        for stl in list(root.iter(ns + "style")):
            for sel, body in re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", stl.text or ""):
                rules[sel] = [tuple(x.strip() for x in decl.split(":", 1)) for decl in body.split(";") if ":" in decl]
            stl.getparent().remove(stl)
        ids = {el.get("id") for el in root.iter() if el.get("id")}
        pre = sid + "-"

        def fix(v: str) -> str:
            return re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{pre}{m.group(1)})" if m.group(1) in ids else m.group(0), v)

        for el in list(root.iter()):
            if not isinstance(el.tag, str):
                if el.getparent() is not None:
                    el.getparent().remove(el)                # comments and processing instructions
                continue
            if el.tag in (ns + "script", ns + "foreignObject", ns + "title", ns + "desc", ns + "metadata"):
                el.getparent().remove(el)
                continue
            cls = el.get("class")
            if cls:
                for c in cls.split():
                    for prop, val in rules.get(c, []):
                        el.set(prop, val)
                del el.attrib["class"]
            for a in list(el.attrib):
                v = el.attrib[a]
                if a.lower().startswith("on") or a.startswith("data-") or a.startswith("{http://www.w3.org/XML"):
                    del el.attrib[a]
                elif a == "id":
                    el.attrib[a] = pre + v
                elif a.endswith("href"):
                    if not v.startswith("#"):
                        raise SystemExit(f"logo {path.name} carries an external reference: {v[:40]}")
                    del el.attrib[a]
                    el.set("href", "#" + pre + v[1:])
                else:
                    el.attrib[a] = fix(v)
        inner = "".join(etree.tostring(ch, encoding="unicode") for ch in root)
        inner = re.sub(r'\sxmlns(:\w+)?="[^"]*"', "", inner)
        inner = re.sub(r">\s+<", "><", inner).strip()
        fill = root.get("fill")
        gopen = f'<g fill="{fill}">' if fill else "<g>"
        self.defs.append(f'<symbol id="{sid}" viewBox="{n2(vx)} {n2(vy)} {n2(vw)} {n2(vh)}">{gopen}{inner}</g></symbol>')
        return vw / vh

    def box(self, file: str, size: float) -> tuple[float, float]:
        """Width and height of a logo drawn inside a size x size square, aspect kept."""
        _, aspect = self.get(file)
        return (size, size / aspect) if aspect >= 1 else (size * aspect, size)

    def use(self, file: str, cx: float, cy: float, size: float) -> str:
        sid, _ = self.get(file)
        w, h = self.box(file, size)
        return f'<use href="#{sid}" x="{n2(cx - w / 2)}" y="{n2(cy - h / 2)}" width="{n2(w)}" height="{n2(h)}"/>'


LOGOS = LogoStore()


# ═════════════════════════════════════════════════════════════════════════════
#  9. CONTENT ATOMS: names, tags and logos, and how they are laid out in a cell
# ═════════════════════════════════════════════════════════════════════════════
class Word:
    """A run of text on one line."""
    kind = "text"

    def __init__(self, s: str, st: Style):
        self.s, self.st = s, st
        self.w = vis(s, st)
        self.up = (ASC - CAP / 2.0) * st.size             # ink above the line's centre (caps are centred on it)
        self.dn = CAP / 2.0 * st.size + ink_dn(s, st)     # ink below it
        self.lup = self.ldn = st.lh / 2.0                 # the line box, for stacking lines evenly

    def draw(self, sink, x, yc, owner, grp, frame, zone):
        """x: left end in the reader's frame, yc: centre line. frame: (ox, oy, angle) of that frame on the page."""
        st = self.st
        out = shown(self.s, st)
        yb = yc + CAP * st.size / 2.0
        CV.note_glyphs(out, st)
        CV.printed.append(out)
        sink.append(f'<text class="{st.name}" x="{n2(x)}" y="{n2(yb)}">{esc(out)}</text>')
        ox, oy, ang = frame
        poly = rot_poly(ox, oy, ang, x, x + self.w, yb - ASC * st.size, yb + ink_dn(self.s, st))
        a = math.radians(ang)
        origin = (ox + x * math.cos(a) - yb * math.sin(a), oy + x * math.sin(a) + yb * math.cos(a))
        CV.item("text", poly, out, st, owner, grp, zone, origin=origin, angle=ang, length=self.w, role="name")


class Pill:
    """A small tag: 'status' (outlined), 'watch' (solid) or 'int' (integration type, with a two-way arrow)."""
    kind = "pill"

    def __init__(self, label: str, style: str):
        self.label, self.style = label, style
        self.st = ST["pill_w"] if style == "watch" else (ST["ipill"] if style == "int" else ST["pill"])
        self.icon = mm(2.9) if style == "int" else 0.0
        self.tw_ = vis(label, self.st)
        self.w = self.tw_ + 2 * PILL_PX + (self.icon + mm(0.8) if self.icon else 0.0)
        self.h = PILL_H
        self.up = self.dn = self.h / 2.0
        self.lup = self.ldn = self.h / 2.0 + mm(0.25)

    def draw(self, sink, x, yc, owner, grp, frame, zone):
        st = self.st
        out = shown(self.label, st)
        y0 = yc - self.h / 2.0
        if self.style == "watch":
            sink.append(f'<rect {rr(x, y0, self.w, self.h, self.h / 2)} fill="{INK}"/>')
        elif self.style == "int":
            sink.append(f'<rect {rr(x + 1.2, y0 + 1.2, self.w - 2.4, self.h - 2.4, self.h / 2 - 1.2)} fill="#FFFFFF" '
                        f'stroke="#8C99AA" stroke-width="2.4"/>')
        else:
            sink.append(f'<rect {rr(x + 1.4, y0 + 1.4, self.w - 2.8, self.h - 2.8, self.h / 2 - 1.4)} fill="#FFFFFF" '
                        f'stroke="{INK}" stroke-width="2.8"/>')
        tx = x + PILL_PX
        if self.icon:
            sink.append(two_way(tx, yc, self.icon, TEXT))
            tx += self.icon + mm(0.8)
        yb = yc + CAP * st.size / 2.0
        CV.note_glyphs(out, st)
        CV.printed.append(out)
        sink.append(f'<text class="{st.name}" x="{n2(tx)}" y="{n2(yb)}">{esc(out)}</text>')
        ox, oy, ang = frame
        a = math.radians(ang)
        CV.item("pill", rot_poly(ox, oy, ang, x, x + self.w, y0, y0 + self.h), out, st, owner, grp, zone)
        origin = (ox + tx * math.cos(a) - yb * math.sin(a), oy + tx * math.sin(a) + yb * math.cos(a))
        CV.item("text", rot_poly(ox, oy, ang, tx, tx + self.tw_, yb - ASC * st.size, yb + ink_dn(self.label, st)),
                out, st, owner, grp, zone, origin=origin, angle=ang, length=self.tw_)


def two_way(x, yc, w, colour) -> str:
    """Two opposed arrows, w wide, centred on yc: the mark of an integration point."""
    sw = max(1.9, w * 0.085)
    h = w * 0.2
    g = w * 0.19
    out = []
    for dy, d in ((-g, 1), (g, -1)):
        y = yc + dy
        xa, xb = (x, x + w) if d == 1 else (x + w, x)
        out.append(f'<path d="M{n2(xa)} {n2(y)}H{n2(xb)}M{n2(xb - d * h * 1.25)} {n2(y - h)}L{n2(xb)} {n2(y)}'
                   f'L{n2(xb - d * h * 1.25)} {n2(y + h)}" fill="none" stroke="{colour}" stroke-width="{n2(sw)}" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def stack(rows) -> list[float]:
    """Centre lines of rows stacked top to bottom and centred on 0. rows: lists of atoms."""
    ext = [(max(a.lup for a in r), max(a.ldn for a in r)) for r in rows]
    y, cs = 0.0, []
    for i, (up, dn) in enumerate(ext):
        if i:
            gap = ROW_GAP if (rows[i][0].kind != "text" or rows[i - 1][0].kind != "text") else 0.0
            y += gap
        cs.append(y + up)
        y += up + dn
    top_ink = cs[0] - max(a.up for a in rows[0])
    bot_ink = cs[-1] + max(a.dn for a in rows[-1])
    shift = (top_ink + bot_ink) / 2.0
    return [c - shift for c in cs]


def row_len(row) -> float:
    return sum(a.w for a in row) + ATOM_GAP * (len(row) - 1)


def status_tags(nid: str) -> list[str]:
    """The status and requirement tags drawn on a node: all of them, except one that would only repeat its name
    (the node Copilot+ PC is the requirement itself)."""
    return [t for t in NODE[nid]["lic"] if t in STATUS and STATUS[t].lower() != nid.lower()]


def node_pills(nid: str) -> list[Pill]:
    """The tags a node carries besides its licence: status and requirement, integration type, watch."""
    n = NODE[nid]
    out = [Pill(STATUS[t], "status") for t in status_tags(nid)]
    if n["planned"]:
        out.append(Pill(TO_BUILD, "status"))
    if SHOW_INTEGRATION and nid in INT:
        out.append(Pill(INTT[INT[nid]][0], "int"))
    if n["res"]:
        out.append(Pill("Watch", "watch"))
    return out


def licence_keys(nid: str) -> list[str]:
    return [k for k in LIC_KEYS if k in NODE[nid]["lic"]]


# ═════════════════════════════════════════════════════════════════════════════
#  10. THE WHEEL
# ═════════════════════════════════════════════════════════════════════════════
def plan_wheel():
    """Angles of every wedge and cell. Each outermost cell gets one slot (more where a large logo needs the room)
    and a wedge is as wide as its outermost cells together. The wider gaps beside hubs and clusters are paid for
    in angle, so that at the radius of the ring-3 labels every one-slot cell is equally wide."""
    cells = []                   # outermost cells in order: [cluster, ring-2 node, leaf or None, weight, d0, d1]
    for g in CLUSTERS:
        r2 = ring2_order(g)
        for hi, h in enumerate(r2):
            kids = LEAVES[h]
            n_out = max(1, len(kids))
            w = 1.0
            if LOGO.get(h, [None, None])[1] == "Large" and n_out < LARGE_LOGO_SLOTS:
                w = LARGE_LOGO_SLOTS / n_out
            for li, k in enumerate(kids or [None]):
                d0 = GAP_LEAF / 2 if li else (GAP_HUB / 2 if hi else GAP_CLUSTER / 2)
                d1 = GAP_LEAF / 2 if li < n_out - 1 else (GAP_HUB / 2 if hi < len(r2) - 1 else GAP_CLUSTER / 2)
                cells.append([g, h, k, w, d0, d1])
    r_ref = (R3_IN + R_OUT - CAP_RIM) / 2.0
    extra = [math.degrees((c[4] + c[5] - GAP_LEAF) / r_ref) for c in cells]
    total = sum(c[3] for c in cells)
    unit = (360.0 - sum(extra)) / total
    spans = [c[3] * unit + e for c, e in zip(cells, extra)]
    first = sum(sp for c, sp in zip(cells, spans) if c[0] == CLUSTERS[0])
    psi = -first / 2.0           # the first cluster is centred on 12 o'clock
    layout = []
    for c, sp in zip(cells, spans):
        g, h, k, w, d0, d1 = c
        if not layout or layout[-1][0] != g:
            layout.append([g, psi, psi, []])
        row = layout[-1][3]
        if not row or row[-1][0] != h:
            row.append([h, psi, psi, []])
        if k is not None:
            row[-1][3].append((k, psi, psi + sp, d0, d1))
        psi += sp
        row[-1][2] = psi
        layout[-1][2] = psi
    return layout, unit, total


def cap_segments(cell: Cell, keys: list[str], rad_out: float, sink: list[str], nid: str):
    """The licence cap at the outer edge of a cell: one segment per tag, side by side, each with its letter."""
    r_in, r_out = cell.r1 - cell.cap, cell.r1
    if not keys:
        a0 = _edge(cell.p0, cell.d0, r_in, +1)
        a1 = _edge(cell.p1, cell.d1, r_in, -1)
        p, q = pol(r_in, a0), pol(r_in, a1)
        sink.append(f'<path d="M{n2(p[0])} {n2(p[1])}A{n2(r_in)} {n2(r_in)} 0 0 1 {n2(q[0])} {n2(q[1])}" fill="none" '
                    f'stroke="{HOLLOW_EDGE}" stroke-width="3.2"/>')
        return
    a0 = _edge(cell.p0, cell.d0, r_out, +1)
    a1 = _edge(cell.p1, cell.d1, r_out, -1)
    n = len(keys)
    split = mm(0.22)             # half the hairline between two segments
    st = ST["capl"]
    CV.capped[nid] = list(keys)
    if 135.0 < (cell.mid % 360.0) < 315.0:
        keys = keys[::-1]        # lower and left side: clockwise runs right to left or bottom to top
    for i, k in enumerate(keys):
        s0 = cell.p0 if i == 0 else a0 + (a1 - a0) * i / n
        s1 = cell.p1 if i == n - 1 else a0 + (a1 - a0) * (i + 1) / n
        d0 = cell.d0 if i == 0 else split
        d1 = cell.d1 if i == n - 1 else split
        rad = (0.0, rad_out if i == 0 else 0.0, rad_out if i == n - 1 else 0.0, 0.0)
        sink.append(f'<path d="{sector_path(r_in, r_out, s0, s1, d0, d1, rad)}" fill="{LIC[k]["hex"]}"/>')
        mid_a = a0 + (a1 - a0) * (i + 0.5) / n
        x, y = pol((r_in + r_out) / 2.0, mid_a)
        letter = LIC[k]["letter"]
        w = tw(letter, st)
        yb = y + CAP * st.size / 2.0
        CV.note_glyphs(letter, st)
        sink.append(f'<text class="capl" x="{n2(x - w / 2)}" y="{n2(yb)}" style="fill:{LIC[k]["on"]}">{letter}</text>')
        CV.item("letter", [(x - w / 2, yb - CAP * st.size), (x + w / 2, yb - CAP * st.size), (x + w / 2, yb), (x - w / 2, yb)],
                letter, st, nid, zone=("cap", r_in, r_out))


def fit_logo(cell: Cell, file: str, kind: str, r_lo: float, r_hi: float):
    """The largest upright logo (up to its class size) that fits at the outer end of [r_lo, r_hi].
    Returns (size, u_centre, inner radius it reaches) or None."""
    target, floor = LOGO_SIZE[kind], LOGO_MIN[kind]
    size = target
    while size >= floor - 1e-6:
        w, h = LOGOS.box(file, size)
        ext = (abs(w * cell.er[0]) + abs(h * cell.er[1])) / 2.0        # half its extent along the centre ray
        uc = r_hi - PAD_OUT - ext
        cx, cy = cell.page(uc, cell.t0)
        pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        if uc - ext >= r_lo and cell.holds(pts, PAD_SIDE * 0.9, r_lo, r_hi - PAD_OUT * 0.5):
            return size, uc, uc - ext
        size -= mm(0.25)
    return None


def place_logo(cell: Cell, file: str, size: float, uc: float, sink: list[str], nid: str):
    cx, cy = cell.page(uc, cell.t0)
    w, h = LOGOS.box(file, size)
    sink.append(LOGOS.use(file, cx, cy, size))
    CV.item("logo", [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)],
            Path(file).name, None, nid, zone=("label",))


def seat_rows(cell: Cell, rows, u_a: float, u_b: float, align: str):
    """Seat rows of atoms along the centre ray between u_a and u_b. align 'in': every row starts at the same
    radius, as close to the hub as the cell is wide enough; 'out': every row ends at u_b, by the rim.
    Returns (start radius per row, centre line per row) or None if a row does not fit."""
    cs = stack(rows)
    exts = [max(abs(c - max(a.up for a in row)), abs(c + max(a.dn for a in row))) for row, c in zip(rows, cs)]
    if align == "in":
        u_s = max([u_a] + [cell.umin(e + PAD_SIDE) for e in exts])
        if any(u_s + row_len(row) > u_b + 0.01 for row in rows):
            return None
        return [u_s] * len(rows), cs
    starts = [u_b - row_len(row) for row in rows]
    for u0, e in zip(starts, exts):
        if u0 < u_a - 0.01 or cell.hw(u0) < e + PAD_SIDE - 0.01:
            return None
    return starts, cs


def label_options(nid: str, st: Style):
    """The arrangements a name and its tags may take, best first: one row; name over tags; name on two lines
    with the tags after the second; name on two lines over the tags."""
    name = keep(nid)
    pills = node_pills(nid)
    words = name.split(" ")
    tail = sum(p.w for p in pills) + ATOM_GAP * len(pills)
    out = [[[Word(name, st)] + pills]]
    if pills:
        out.append([[Word(name, st)], pills])
    if len(words) > 1:
        splits = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
        a, b = min(splits, key=lambda ab: (max(vis(ab[0], st), vis(ab[1], st) + tail), abs(vis(ab[0], st) - vis(ab[1], st))))
        out.append([[Word(a, st)], [Word(b, st)] + pills])
        if pills:
            a, b = min(splits, key=lambda ab: max(vis(ab[0], st), vis(ab[1], st)))
            out.append([[Word(a, st)], [Word(b, st)], pills])
    return out


def radial_label(cell: Cell, nid: str, st: Style, u_a: float, u_b: float, sink: list[str], zone, align="in"):
    """Name and tags along the cell's centre ray. Ring 2 ('in'): the first arrangement that fits, starting at the
    hub side. Ring 3 ('out'): ending at the rim, the first arrangement no deeper than LEAF_DEPTH, else the
    shallowest one that fits."""
    fits = []
    for rows in label_options(nid, st):
        got = seat_rows(cell, rows, u_a, u_b, align)
        if got:
            fits.append((rows, got, max(row_len(r) for r in rows)))
            if align == "in" or fits[-1][2] <= LEAF_DEPTH:
                break
    if not fits:
        CV.problems.append(f"label does not fit its cell: {nid}")
        rows = label_options(nid, st)[-1]
        fits = [(rows, ([u_a] * len(rows), stack(rows)), 0.0)]
    rows, (starts, cs), _ = fits[-1] if (align == "in" or fits[-1][2] <= LEAF_DEPTH) else min(fits, key=lambda f: f[2])
    ang = cell.mid - 90.0 if cell.right else cell.mid + 90.0
    sg = 1.0 if cell.right else -1.0
    frame = (WCX, WCY, ang)
    inner = [f'<g transform="translate({n2(WCX)} {n2(WCY)}) rotate({n2(ang)})">']
    for row, c, u in zip(rows, cs, starts):
        # atoms keep their reading order; on the left half the reader's frame is turned half round, so the
        # first atom is the one furthest from the centre
        for a in (row if cell.right else row[::-1]):
            x = u if cell.right else -(u + a.w)
            a.draw(inner, x, sg * cell.t0 + c, nid, None, frame, zone)
            u += a.w + ATOM_GAP
    inner.append("</g>")
    sink.extend(inner)


def centred_radial(cell: Cell, rows, u_a: float, u_b: float, sink, owner, zone) -> bool:
    """Rows of atoms along the centre ray, each centred between u_a and u_b. False if they do not fit."""
    cs = stack(rows)
    mid = (u_a + u_b) / 2.0
    for row, c in zip(rows, cs):
        ext = max(abs(c - max(a.up for a in row)), abs(c + max(a.dn for a in row)))
        ln = row_len(row)
        if ln > u_b - u_a or cell.hw(mid - ln / 2.0) < ext + PAD_SIDE:
            return False
    ang = cell.mid - 90.0 if cell.right else cell.mid + 90.0
    sg = 1.0 if cell.right else -1.0
    sink.append(f'<g transform="translate({n2(WCX)} {n2(WCY)}) rotate({n2(ang)})">')
    for row, c in zip(rows, cs):
        u = mid - row_len(row) / 2.0
        for a in (row if cell.right else row[::-1]):
            x = u if cell.right else -(u + a.w)
            a.draw(sink, x, sg * cell.t0 + c, owner, None, (WCX, WCY, ang), zone)
            u += a.w + ATOM_GAP
    sink.append("</g>")
    return True


def arc_word(sink, s: str, st: Style, rho_c: float, psi_c: float, flip: bool, owner, grp, zone):
    """One line of text along a circle, its cap height centred on radius rho_c and its middle at angle psi_c.
    Set glyph by glyph (each one upright on its own tangent), so every renderer places it the same way.
    flip: the lower half of the wheel, where text runs anticlockwise so that it is never upside down."""
    out = shown(s, st)
    CV.note_glyphs(out, st)
    CV.printed.append(out)
    total = vis(s, st)
    half_cap = CAP * st.size / 2.0
    rho_b = rho_c + half_cap if flip else rho_c - half_cap          # baseline radius
    sink.append(f'<g aria-label="{esc(out)}">')
    for i, ch in enumerate(out):
        if ch in (" ", NBSP):
            continue
        w_ch = FONTS.width(ch, st.family, st.weight, st.size)
        x0 = FONTS.width(out[:i + 1], st.family, st.weight, st.size) - w_ch + st.ls * i   # start, kerning included
        m = x0 + w_ch / 2.0 - total / 2.0
        psi = psi_c + math.degrees(m / rho_c) * (-1.0 if flip else 1.0)
        px, py = pol(rho_b, psi)
        ang = psi + 180.0 if flip else psi
        sink.append(f'<text class="{st.name}" transform="translate({n2(px)} {n2(py)}) rotate({n2(ang)})" x="{n2(-w_ch / 2)}">{esc(ch)}</text>')
        CV.item("glyph", rot_poly(px, py, ang, -w_ch / 2, w_ch / 2, -ASC * st.size, ink_dn(ch, st)), ch, st, owner, grp, zone,
                role="name")
    sink.append("</g>")
    return total


def arc_rows(cell: Cell, rows, r_lo: float, r_hi: float, pad_r: float):
    """Seat rows of atoms on concentric arcs inside [r_lo, r_hi], centred on the cell's bisector.
    Returns the centre radius of each row, or None if a row is wider than the cell there."""
    cs = stack(rows)
    flip = 90.0 < (cell.mid % 360.0) < 270.0
    mid = (r_lo + r_hi) / 2.0
    radii = [mid + c if flip else mid - c for c in cs]
    for row, c, rho in zip(rows, cs, radii):
        up, dn = max(a.up for a in row), max(a.dn for a in row)
        lo = rho - (up if flip else dn)
        hi = rho + (dn if flip else up)
        if lo < r_lo + pad_r - 0.01 or hi > r_hi - pad_r + 0.01:
            return None
        half = math.radians((cell.p1 - cell.p0) / 2.0)
        room = half - math.asin(min(1.0, (max(cell.d0, cell.d1) + abs(cell.t0) + PAD_SIDE * 1.5) / lo))
        if row_len(row) / 2.0 / rho > room:
            return None
    return radii


def arc_draw(cell: Cell, rows, radii, sink, owner, zone):
    flip = 90.0 < (cell.mid % 360.0) < 270.0
    centre = cell.mid + math.degrees(math.atan2(cell.t0, (cell.r0 + cell.r1) / 2.0))
    for row, rho in zip(rows, radii):
        total = row_len(row)
        x = -total / 2.0
        for a in row:
            m = x + a.w / 2.0
            psi = centre + math.degrees(m / rho) * (-1.0 if flip else 1.0)
            if a.kind == "text":
                arc_word(sink, a.s, a.st, rho, psi, flip, owner, None, zone)
            else:
                px, py = pol(rho, psi)
                ang = psi + 180.0 if flip else psi
                sink.append(f'<g transform="translate({n2(px)} {n2(py)}) rotate({n2(ang)})">')
                a.draw(sink, -a.w / 2.0, 0.0, owner, None, (px, py, ang), zone)
                sink.append("</g>")
            x += a.w + ATOM_GAP


def curved_label(cell: Cell, nid: str, st: Style, r_lo: float, r_hi: float, sink, zone) -> bool:
    """Name (one or two lines) and tags on arcs. Returns False if nothing fits, so the caller can go radial."""
    name = keep(nid)
    pills = node_pills(nid)
    two = split2(nid, st)
    options = [[[Word(name, st)]] + ([pills] if pills else [])]
    if two:
        options.append([[Word(two[0], st)], [Word(two[1], st)]] + ([pills] if pills else []))
    for rows in options:
        radii = arc_rows(cell, rows, r_lo, r_hi, mm(1.2))
        if radii:
            arc_draw(cell, rows, radii, sink, nid, zone)
            return True
    return False


def draw_node(nid: str, cell: Cell, ring: int):
    """A ring-2 or ring-3 cell: tinted body, licence cap, name, tags and logo."""
    n = NODE[nid]
    keys = licence_keys(nid)
    solo = cell.kind == "solo"
    hubish = ring == 2
    rad_in = RAD2 if hubish else RAD3
    rad_out = RAD3 if (solo or not hubish) else RAD2
    sink = [f'<g class="node" data-node="{esc(nid)}" data-ring="{ring}" data-cluster="{n["g"]}" '
            f'data-licence="{" ".join(keys)}">', f"<title>{esc(nid)}</title>"]
    full = sector_path(cell.r0, cell.r1, cell.p0, cell.p1, cell.d0, cell.d1, (rad_in, rad_out, rad_out, rad_in))
    if keys:
        base = LIC[keys[0]]["hex"]
        if solo:
            sink.append(f'<path d="{full}" fill="{mix(base, LEAF_MIX)}"/>')
            sink.append(f'<path d="{sector_path(cell.r0, R2_OUT, cell.p0, cell.p1, cell.d0, cell.d1, (rad_in, 0, 0, rad_in))}" '
                        f'fill="{mix(base, HUB_MIX)}"/>')
        else:
            sink.append(f'<path d="{full}" fill="{mix(base, HUB_MIX if hubish else LEAF_MIX)}"/>')
    else:
        inset = sector_path(cell.r0 + 1.6, cell.r1 - 1.6, cell.p0, cell.p1, cell.d0 + 1.6, cell.d1 + 1.6,
                            (rad_in, rad_out, rad_out, rad_in))
        sink.append(f'<path d="{inset}" fill="#FFFFFF" stroke="{HOLLOW_EDGE}" stroke-width="3.2"/>')
    cap_segments(cell, keys, rad_out, sink, nid)

    st = (ST["hub_l"] if (cell.slots >= CURVE_MIN_SLOTS and not solo) else ST["hub"]) if hubish else ST["leaf"]
    zone_lo = cell.r0
    zone_hi = cell.r1 - cell.cap
    zone = ("label", zone_lo, zone_hi)
    u_a, u_b = zone_lo + PAD_IN, zone_hi - PAD_OUT
    logo = LOGO.get(nid)
    curved = False
    if hubish and not solo and cell.slots >= CURVE_MIN_SLOTS and abs(math.sin(math.radians(cell.mid))) < math.sin(math.radians(45)):
        # wide cells near the top and bottom of the wheel: a curved label reads nearly level there
        r_hi_text = zone_hi
        got = None
        if logo:
            got = fit_logo(cell, logo[0], logo[1], zone_lo + PAD_IN, zone_hi)
            if got:
                r_hi_text = got[2] - mm(0.6)
        if curved_label(cell, nid, st, zone_lo, r_hi_text, sink, zone):
            curved = True
            if got:
                place_logo(cell, logo[0], got[0], got[1], sink, nid)
    if not curved:
        if logo:
            # ring-2 logos sit at the outer end of ring 2, ring-3 logos at the outer end of ring 3
            near = hubish and (not solo or logo[1] != "Small")
            hi = (R2_OUT - CAP_HUB) if near else zone_hi
            got = fit_logo(cell, logo[0], logo[1], zone_lo + PAD_IN, hi)
            if got:
                place_logo(cell, logo[0], got[0], got[1], sink, nid)
                u_b = min(u_b, got[2] - mm(1.6))
            else:
                CV.problems.append(f"logo does not fit its cell: {nid}")
        radial_label(cell, nid, st, u_a, u_b, sink, zone, "in" if hubish else "out")
    sink.append("</g>")
    CV.parts.extend(sink)
    CV.placed[nid] += 1
    CV.cells[nid] = cell


def draw_cluster(g: str, p0: float, p1: float):
    cell = Cell(g, "cluster", p0, p1, R1_IN, R1_OUT, GAP_CLUSTER / 2, GAP_CLUSTER / 2)
    CV.wedges[g] = cell
    sink = [f'<g class="cluster" data-cluster="{g}">', f"<title>{esc(CLUSTER_LABEL[g])}</title>",
            f'<path d="{sector_path(R1_IN, R1_OUT, p0, p1, cell.d0, cell.d1, (RAD1, RAD1, RAD1, RAD1))}" fill="{RING1_FILL}"/>']
    st = ST["cluster"]
    name = CLUSTER_LABEL[g]
    zone = ("label", R1_IN, R1_OUT)
    options = [[[Word(name, st)]]]
    two = split2(name, st)
    if two:
        options.append([[Word(two[0], st)], [Word(two[1], st)]])
    for rows in options:
        radii = arc_rows(cell, rows, R1_IN, R1_OUT, mm(2.0))
        if radii:
            arc_draw(cell, rows, radii, sink, "cluster:" + g, zone)
            break
    else:
        # a wedge too narrow for a curved name carries it along the radius instead
        for rows in options:
            if centred_radial(cell, rows, R1_IN + mm(2.5), R1_OUT - mm(2.5), sink, "cluster:" + g, zone):
                break
        else:
            CV.problems.append(f"cluster name does not fit its wedge: {name}")
    sink.append("</g>")
    CV.parts.extend(sink)


def person(cx, cy, s, colour) -> str:
    """A simple person: head and shoulders, s tall."""
    r = s * 0.2
    return (f'<circle cx="{n2(cx)}" cy="{n2(cy - s * 0.27)}" r="{n2(r)}" fill="{colour}"/>'
            f'<path d="M{n2(cx - s * 0.4)} {n2(cy + s * 0.5)}V{n2(cy + s * 0.36)}A{n2(s * 0.4)} {n2(s * 0.36)} 0 0 1 '
            f'{n2(cx + s * 0.4)} {n2(cy + s * 0.36)}V{n2(cy + s * 0.5)}Z" fill="{colour}"/>')


def draw_core():
    """The centre: the User, the bright point everything starts from, with the name of the brain set round it."""
    core = Cell(USER, "core", 0.0, 360.0, 0.0, R_CORE, 0.0, 0.0)
    sink = [f'<g class="node" data-node="{esc(USER)}" data-ring="0" data-cluster="{CORE}" data-licence="">',
            f"<title>{esc(USER)}</title>",
            f'<circle cx="{n2(WCX)}" cy="{n2(WCY)}" r="{n2(R_CORE)}" fill="{CORE_FILL}"/>']
    r_in = R_CORE * 0.43
    sink.append(f'<circle cx="{n2(WCX)}" cy="{n2(WCY)}" r="{n2(r_in)}" fill="#FFFFFF"/>')
    band = (r_in + R_CORE) / 2.0
    arc_word(sink, BRAIN_NAME, ST["core_t"], band, 0.0, False, "core", None, ("ring", r_in, R_CORE))
    arc_word(sink, "Starting point of the map", ST["core_s"], band, 180.0, True, "core", None, ("ring", r_in, R_CORE))
    for psi in (-90.0, 90.0):
        x, y = pol(band, psi)
        sink.append(f'<circle cx="{n2(x)}" cy="{n2(y)}" r="{n2(mm(1.0))}" fill="#B9C8E2"/>')
    sink.append(person(WCX, WCY - mm(7.0), mm(21.0), CORE_FILL))
    st = ST["core_u"]
    yb = WCY + mm(17.2)
    w = vis(USER, st)
    CV.note_glyphs(USER, st)
    CV.printed.append(USER)
    sink.append(f'<text class="core_u" x="{n2(WCX - w / 2)}" y="{n2(yb)}">{esc(USER)}</text>')
    CV.item("text", [(WCX - w / 2, yb - ASC * st.size), (WCX + w / 2, yb - ASC * st.size), (WCX + w / 2, yb + ink_dn(USER, st)),
                     (WCX - w / 2, yb + ink_dn(USER, st))], USER, st, "core", zone=("disc", r_in), origin=(WCX - w / 2, yb),
            angle=0.0, length=w, role="name")
    sink.append("</g>")
    CV.parts.extend(sink)
    CV.placed[USER] += 1
    CV.cells[USER] = core


def draw_wheel():
    layout, unit, total = plan_wheel()
    CV.unit, CV.total_slots = unit, total
    CV.add('<g id="wheel">')
    for g, g0, g1, row in layout:
        for hi, (h, h0, h1, leaf_spans) in enumerate(row):
            d0 = GAP_CLUSTER / 2 if hi == 0 else GAP_HUB / 2
            d1 = GAP_CLUSTER / 2 if hi == len(row) - 1 else GAP_HUB / 2
            if leaf_spans:
                cell = Cell(h, "hub", h0, h1, R2_IN, R2_OUT, d0, d1, CAP_HUB)
                cell.slots = (h1 - h0) / unit
                draw_node(h, cell, 2)
                for k, k0, k1, e0, e1 in leaf_spans:
                    leaf = Cell(k, "leaf", k0, k1, R3_IN, R_OUT, e0, e1, CAP_RIM)
                    leaf.slots = (k1 - k0) / unit
                    draw_node(k, leaf, 3)
            else:
                cell = Cell(h, "solo", h0, h1, R2_IN, R_OUT, d0, d1, CAP_RIM)
                cell.slots = (h1 - h0) / unit
                draw_node(h, cell, 2)
        draw_cluster(g, g0, g1)
    draw_core()
    CV.add("</g>")
    CV.layout = layout


# ═════════════════════════════════════════════════════════════════════════════
#  11. THE PAGE ROUND THE WHEEL: header, keys, shield, credits, footer
# ═════════════════════════════════════════════════════════════════════════════
X0, X1 = MARGIN, PW - MARGIN


def heading(x, y, s, owner, w=None):
    """A small capital heading with a rule under it. Returns the y of the rule."""
    CV.text(x, y, s, ST["h"], owner=owner)
    if w:
        CV.add(f'<path d="M{n2(x)} {n2(y + mm(2.1))}H{n2(x + w)}" stroke="{NAVY}" stroke-width="3.2"/>')
    return y + mm(2.1)


def para(x, y, width, segs, owner, st_key="body", bold_key="body_b", lh=None, align="start"):
    """Wrapped text made of (string, bold) runs. y is the first baseline; align 'end' sets it flush right at
    x + width. Returns the baseline after the last line."""
    st_r, st_b = ST[st_key], ST[bold_key]
    lh = lh or st_r.lh
    toks = [(w_, st_b if b else st_r) for s, b in segs for w_ in s.split(" ") if w_]
    sp = tw(" ", st_r)
    lines, cur, cw = [], [], 0.0
    for w_, st in toks:
        ww = vis(w_, st)
        need = ww if not cur else cw + sp + ww
        if cur and need > width:
            lines.append((cur, cw))
            cur, cw = [(w_, st)], ww
        else:
            cur.append((w_, st))
            cw = need
    if cur:
        lines.append((cur, cw))
    for ln, lw in lines:
        cx = x if align == "start" else x + width - lw
        i = 0
        while i < len(ln):
            j = i
            while j + 1 < len(ln) and ln[j + 1][1] is ln[i][1]:
                j += 1
            run = " ".join(w_ for w_, _ in ln[i:j + 1])
            CV.text(cx, y, run, ln[i][1], owner=owner)
            cx += vis(run, ln[i][1]) + sp
            i = j + 1
        y += lh
    return y


def hpill(x, yc, pill: Pill, owner) -> float:
    """A tag drawn level on the page (for the keys). Returns its width."""
    sink: list[str] = []
    pill.draw(sink, x, yc, owner, None, (0.0, 0.0, 0.0), None)
    CV.parts.extend(sink)
    return pill.w


def swatch(x, yc, keys, owner, w=mm(9.6), h=mm(5.8), r=mm(1.3)):
    """A cap as it appears on the wheel: one segment and letter per licence tag (hollow where there is none)."""
    if not keys:
        CV.add(f'<rect {rr(x + 1.6, yc - h / 2 + 1.6, w - 3.2, h - 3.2, r - 1.0)} fill="#FFFFFF" stroke="{HOLLOW_EDGE}" stroke-width="3.2"/>')
        return
    n = len(keys)
    st = ST["capl"]
    cid = f"sw{len(CV.parts)}"
    CV.add(f'<clipPath id="{cid}"><rect {rr(x, yc - h / 2, w, h, r)}/></clipPath>')
    CV.add(f'<g clip-path="url(#{cid})">')
    for i, k in enumerate(keys):
        gap = mm(0.22)
        xa = x + w * i / n + (gap if i else 0)
        xb = x + w * (i + 1) / n - (gap if i < n - 1 else 0)
        CV.add(f'<rect x="{n2(xa)}" y="{n2(yc - h / 2)}" width="{n2(xb - xa)}" height="{n2(h)}" fill="{LIC[k]["hex"]}"/>')
    CV.add("</g>")
    for i, k in enumerate(keys):
        lw = tw(LIC[k]["letter"], st)
        CV.note_glyphs(LIC[k]["letter"], st)
        CV.add(f'<text class="capl" x="{n2(x + w * (i + 0.5) / n - lw / 2)}" y="{n2(yc + CAP * st.size / 2)}" '
               f'style="fill:{LIC[k]["on"]}">{LIC[k]["letter"]}</text>')


def draw_header():
    st, st_l = ST["title"], ST["title_l"]
    y = mm(13.0) + CAP * st.size
    CV.runs(X0 - mm(1.3), y, [(BRAIN_NAME, st), (TITLE_TAIL, st_l)], owner="header")      # one line, one text element
    ys = y + mm(11.6)
    CV.text(X0, ys, SUBTITLE, ST["subtitle"], owner="header")
    sst = ST["stamp"]                       # the stamp, flush right on the subtitle's line
    w = vis(STAMP, sst)
    px, ph = mm(3.6), mm(7.6)
    bx = X1 - w - 2 * px
    CV.add(f'<rect {rr(bx + 1.6, ys - CAP * sst.size / 2 - ph / 2 + 1.6, w + 2 * px - 3.2, ph - 3.2, ph / 2 - 1.6)} fill="none" '
           f'stroke="{NAVY}" stroke-width="3.2"/>')
    CV.text(bx + px, ys, STAMP, sst, owner="header")
    CV.boxes.append({"id": "header", "x0": X0 - mm(1.6), "y0": mm(11.0), "x1": X1, "y1": ys + mm(4.4)})


def draw_how_to_read(x, y, w):
    """Top-left corner: the wheel from the centre outwards."""
    owner = "how"
    y0 = y
    y = heading(x, y, "How to read the wheel", owner, w) + mm(6.4)
    rows = [("Centre:", f"the {USER}, the starting point of the map."),
            ("Ring 1:", f"the {len(CLUSTERS)} clusters."),
            ("Ring 2:", f"{len(RING2)} nodes: the hubs, and nodes with no parent in their cluster."),
            ("Ring 3:", f"the {len(RING3)} nodes that hang off a hub. Where nothing hangs off a ring-2 node, "
                        "its cell runs out to the rim."),
            ("Parent:", "the node in the same cluster that links to it; where several do, the one with the most links."),
            ("Size:", "a wedge is as wide as its outermost cells: one slot each, more under a large logo.")]
    for k, v in rows:
        y = para(x, y, w, [(k, True), (v, False)], owner) + mm(1.1)
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.4), "shaped": True})
    return y


def draw_anatomy(x, y, w):
    """Top-right corner: one cell taken apart: name, tag and the licence cap."""
    owner = "anatomy"
    y0 = y
    y = heading(x, y, "How to read a cell", owner, w) + mm(4.8)
    pick = [n for n in RING3 if len(licence_keys(n)) >= 2 and status_tags(n)]
    eg = pick[0] if pick else next(n for n in RING3 if licence_keys(n))
    keys = licence_keys(eg)
    sm = ST["small_b"]
    side = vis("Licence cap", sm) + mm(5.2)
    cw, h = w - side, mm(11.5)
    capw = CAP_RIM
    cid = f"an{len(CV.parts)}"
    CV.add(f'<clipPath id="{cid}"><rect {rr(x, y, cw, h, RAD3)}/></clipPath>')
    CV.add(f'<g clip-path="url(#{cid})"><rect x="{n2(x)}" y="{n2(y)}" width="{n2(cw)}" height="{n2(h)}" '
           f'fill="{mix(LIC[keys[0]]["hex"], LEAF_MIX)}"/>')
    st = ST["capl"]
    for i, k in enumerate(keys):
        ya = y + h * i / len(keys) + (mm(0.22) if i else 0)
        yb = y + h * (i + 1) / len(keys) - (mm(0.22) if i < len(keys) - 1 else 0)
        CV.add(f'<rect x="{n2(x + cw - capw)}" y="{n2(ya)}" width="{n2(capw)}" height="{n2(yb - ya)}" fill="{LIC[k]["hex"]}"/>')
    CV.add("</g>")
    for i, k in enumerate(keys):
        lw = tw(LIC[k]["letter"], st)
        CV.note_glyphs(LIC[k]["letter"], st)
        CV.add(f'<text class="capl" x="{n2(x + cw - capw / 2 - lw / 2)}" y="{n2(y + h * (i + 0.5) / len(keys) + CAP * st.size / 2)}" '
               f'style="fill:{LIC[k]["on"]}">{LIC[k]["letter"]}</text>')
    yc = y + h / 2
    sink: list[str] = []
    name = Word(keep(eg), ST["leaf"])
    pills = node_pills(eg)
    total = name.w + sum(ATOM_GAP + p.w for p in pills)
    cx = x + cw - capw - PAD_OUT - total
    x_name = cx
    name.draw(sink, cx, yc, owner, None, (0.0, 0.0, 0.0), None)
    cx += name.w + ATOM_GAP
    x_tag = cx
    for p_ in pills:
        p_.draw(sink, cx, yc, owner, None, (0.0, 0.0, 0.0), None)
        cx += p_.w + ATOM_GAP
    CV.parts.extend(sink)
    # what is what: the cap beside the cell, name and tag under it
    CV.add(f'<path d="M{n2(x + cw + mm(1.0))} {n2(yc)}H{n2(x + cw + mm(3.6))}" stroke="{MUTED}" stroke-width="2.6"/>')
    CV.text(x + w, yc + CAP * sm.size / 2, "Licence cap", sm, anchor="end", owner=owner)
    yt = y + h + mm(5.8)
    marks = [(x_name + name.w / 2, "Name")]
    if pills:
        marks.append((x_tag + (cx - ATOM_GAP - x_tag) / 2, "Tag"))
    for mx, label in marks:
        CV.add(f'<path d="M{n2(mx)} {n2(y + h + mm(0.9))}V{n2(y + h + mm(2.5))}" stroke="{MUTED}" stroke-width="2.6"/>')
        CV.text(mx, yt, label, sm, anchor="middle", owner=owner)
    yt += mm(6.6)
    tags = [L[t][0] for t in NODE[eg]["lic"] if t in STATUS]
    said = f"{eg}: " + " and ".join(L[k][0] for k in keys) + ("; " + ", ".join(tags) if tags else "") + "."
    yt = para(x, yt, w, [(said, False)], owner, "small", "small_b")
    yt = para(x, yt + mm(0.8), w, [("A cell is tinted to match its cap: where the cap has several colours, the one highest in the key.", False)],
              owner, "small", "small_b")
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": yt - mm(2.4), "shaped": True})
    return yt


def shield_icon(x, y, s) -> str:
    """The green shield with a tick, s wide and 1.2 s tall, top-left corner at (x, y)."""
    k = s / 100.0
    p = lambda a, b: f"{n2(x + a * k)} {n2(y + b * k)}"
    return (f'<path d="M{p(50, 0)}L{p(96, 16)}V{n2(y + 60 * k)}C{p(96, 90)} {p(74, 109)} {p(50, 120)}'
            f'C{p(26, 109)} {p(4, 90)} {p(4, 60)}V{n2(y + 16 * k)}Z" fill="{SHIELD}"/>'
            f'<path d="M{p(28, 61)}L{p(44, 77)}L{p(73, 44)}" fill="none" stroke="#FFFFFF" stroke-width="{n2(10 * k)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def draw_shield(x, y, w):
    """Enterprise Data Protection: a shield beside the wheel, in Alex's wording, with no links."""
    assert ISLANDS == [EDP], f"expected one stand-alone node (Enterprise Data Protection), found {ISLANDS}"
    n = NODE[EDP]
    owner = "node:" + EDP
    pad = mm(6.0)
    sw = mm(27.0)
    keys = licence_keys(EDP)
    CV.add(f'<g class="node" data-node="{esc(EDP)}" data-ring="shield" data-cluster="{n["g"]}" data-licence="{" ".join(keys)}">')
    CV.add(f"<title>{esc(EDP)}</title>")
    mark = len(CV.parts)
    yy = y + pad
    CV.parts.append(shield_icon(x + pad - mm(1.0), yy, sw))
    tx = x + pad + sw + mm(4.0)
    st = ST["edp_t"]
    words = EDP.split(" ")
    yb = yy + CAP * st.size + mm(1.6)
    CV.text(tx, yb, " ".join(words[:2]), st, owner=owner)
    yb += st.lh
    CV.text(tx, yb, " ".join(words[2:]), st, owner=owner)
    yc = yb + mm(7.4)
    pw_ = hpill(tx, yc, Pill("Stands on its own", "status"), owner)
    hpill(tx + pw_ + mm(1.5), yc, Pill("No links", "status"), owner)
    ytext = max(yy + sw * 1.2, yc + PILL_H / 2) + mm(8.0)
    yend = para(x + pad, ytext, w - 2 * pad, [(n["d"], False)], owner, "edp", "edp")
    yend += mm(1.8)
    swatch(x + pad, yend - CAP * ST["small_b"].size / 2, keys, owner, w=mm(7.6), h=mm(4.6))
    CV.text(x + pad + mm(9.8), yend, " + ".join(L[k][0] for k in keys) if keys else NO_TAG, ST["small_b"], owner=owner)
    CV.capped[EDP] = keys
    h = yend + pad - mm(0.6) - y
    CV.parts.insert(mark, f'<rect {rr(x, y, w, h, mm(4.5))} fill="{SHIELD_TINT}"/>'
                          f'<rect {rr(x + 1.8, y + 1.8, w - 3.6, h - 3.6, mm(4.5) - 1.8)} fill="none" stroke="{SHIELD}" stroke-width="3.6"/>')
    CV.add("</g>")
    CV.placed[EDP] += 1
    CV.boxes.append({"id": owner, "x0": x, "y0": y, "x1": x + w, "y1": y + h})
    return y + h


def draw_credits(x, y, w):
    """Copilot credits in one small panel: the rate, the two ways to buy, the four drivers."""
    owner = "credits"
    k = "credits"
    pad = mm(6.0)
    mark = len(CV.parts)
    yy = y + pad + mm(3.4)
    swatch(x + pad, yy - CAP * ST["h"].size / 2, [k], owner, w=mm(6.2), h=mm(5.8))
    CV.text(x + pad + mm(8.6), yy, L[k][0], ST["h"], owner=owner)
    st = ST["fig"]
    yb = yy + mm(6.4) + CAP * st.size
    CV.text(x + pad - mm(0.5), yb, "1 credit = US$0.01", st, owner=owner)
    yb += mm(8.4)
    yb = para(x + pad, yb, w - 2 * pad, [("One Copilot credit at the pay-as-you-go rate.", False)], owner, "fig_s", "body_b")
    yb = para(x + pad, yb + mm(1.2), w - 2 * pad, [("Prepaid credits", True), ("are annual, at the lowest per-credit cost.", False)],
              owner, "fig_s", "body_b")
    yb += mm(3.0)
    drivers = [n["id"].split(": ", 1)[1] for n in N if n["id"].startswith("Credits: ")]
    order = ["Models", "Context", "Tools", "Runtime"]
    drivers = [d for d in order if d in drivers] + [d for d in drivers if d not in order]
    words = {1: "One driver", 2: "Two drivers", 3: "Three drivers", 4: "Four drivers"}.get(len(drivers), f"{len(drivers)} drivers")
    CV.text(x + pad, yb, f"{words} of consumption", ST["small_b"], owner=owner)
    yc = yb + mm(6.0)
    cx = x + pad
    for d in drivers:
        cx += hpill(cx, yc, Pill(d, "status"), owner) + mm(1.5)
    h = yc + PILL_H / 2 + pad - y
    CV.parts.insert(mark, f'<rect {rr(x, y, w, h, mm(4.5))} fill="{mix(LIC[k]["hex"], 0.1)}"/>'
                          f'<rect {rr(x + 1.8, y + 1.8, w - 3.6, h - 3.6, mm(4.5) - 1.8)} fill="none" stroke="{LIC[k]["hex"]}" stroke-width="3.6"/>')
    CV.boxes.append({"id": owner, "x0": x, "y0": y, "x1": x + w, "y1": y + h})
    return y + h


def draw_licence_key(x, y, w):
    owner = "key-licence"
    y0 = y
    y = heading(x, y, "How each node is paid for", owner, w) + mm(6.6)
    y = para(x, y, w, [("Every cell ends in a cap.", True),
                       ("Its colour and letter give the licence tag. Two or three colours on one cap: all of them apply. "
                        "Colour means nothing else here: the clusters are named in ring 1.", False)], owner)
    y += mm(3.0)
    counts = collections.Counter(t for n in N for t in n["lic"])
    none = sum(1 for n in N if not licence_keys(n["id"]))
    biggest = max([counts[k] for k in LIC_KEYS] + [none])
    bar_x = x + mm(12.6)
    bar_w = w - mm(12.6) - mm(12.0)
    st = ST["body_b"]
    for k in LIC_KEYS + [None]:
        cnt = counts[k] if k else none
        swatch(x, y - CAP * st.size / 2 + mm(1.6), [k] if k else [], owner)
        CV.text(bar_x, y, L[k][0] if k else NO_TAG, st, owner=owner)
        CV.text(x + w, y, f"{cnt}", ST["num"], anchor="end", owner=owner)
        y += mm(4.6)
        CV.text(bar_x, y, LIC[k]["note"] if k else "structural hubs, placeholders and the hybrid cluster", ST["small"], owner=owner)
        by = y + mm(2.0)             # a thin bar: how many of the nodes carry this tag
        CV.add(f'<rect {rr(bar_x, by, bar_w, mm(1.5), mm(0.75))} fill="{RULE_L}"/>')
        CV.add(f'<rect {rr(bar_x, by, max(mm(1.5), bar_w * cnt / biggest), mm(1.5), mm(0.75))} fill="{LIC[k]["hex"] if k else HOLLOW_EDGE}"/>')
        y += mm(9.0)
    y -= mm(1.4)
    multi = [n["id"] for n in N if len(licence_keys(n["id"])) >= 2]
    y = para(x, y, w, [(f"{len(N)} nodes;", True), (f"{len(multi)} of them carry more than one licence tag, so the counts add up to more.", False)],
             owner, "small", "small_b")
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.0)})
    return y


def draw_tag_key(x, y, w):
    owner = "key-tags"
    y0 = y
    y = heading(x, y, "Tags, markers and logos", owner, w) + mm(7.2)
    st = ST["body"]
    used = [t for t in STATUS if any(t in n["lic"] for n in N)]
    col = x + mm(31.5)
    for t in used:
        hpill(x, y - CAP * st.size / 2, Pill(STATUS[t], "status"), owner)
        CV.text(col, y, L[t][0], st, owner=owner)
        y += mm(6.7)
    if any(n["planned"] for n in N):
        hpill(x, y - CAP * st.size / 2, Pill(TO_BUILD, "status"), owner)
        CV.text(col, y, "Planned: still to build", st, owner=owner)
        y += mm(6.7)
    if any(n["res"] for n in N):
        hpill(x, y - CAP * st.size / 2, Pill("Watch", "watch"), owner)
        y = para(col, y, w - mm(31.5), [("Research flag: see the watch list.", False)], owner) + mm(1.4)
    if SHOW_INTEGRATION and INT:
        cnt = collections.Counter(INT.values())
        hpill(x, y - CAP * st.size / 2, Pill(INTT[cnt.most_common(1)[0][0]][0], "int"), owner)
        y = para(col, y, w - mm(31.5), [("Integration type: see the list below.", False)], owner) + mm(1.4)
    y = para(x, y + mm(0.8), w, [("Logos", True), ("mark the products that have one. They are Microsoft trademarks.", False)], owner) + mm(1.4)
    miq = [n["id"] for n in N if "miq" in n["lic"]]
    if miq:
        y = para(x, y, w, [(L["miq"][0], True), (f"is a family, not a tag on the wheel: the {len(miq)} nodes whose names end in IQ.", False)], owner)
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.0)})
    return y


def draw_integration(x, y, w):
    """The integration lens of the map: every node where something connects into or out of Copilot, by type."""
    if not (SHOW_INTEGRATION and INT):
        return y
    owner = "integration"
    y0 = y
    y = heading(x, y, f"Integration points: {len(INT)} nodes, by type", owner, w) + mm(6.4)
    for k in INTT:
        nodes = [n for n in INT if INT[n] == k]
        if nodes:
            y = para(x, y, w, [(f"{INTT[k][0]} ({len(nodes)}):", True), (", ".join(nodes) + ".", False)], owner, "small", "small_b") + mm(1.2)
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.0)})
    return y


def draw_watch(x, y, w):
    owner = "watch"
    y0 = y
    watch = [n for n in N if n["res"]]
    if not watch:
        return y
    y = heading(x, y, f"Watch list: {len(watch)} research flags", owner, w) + mm(6.6)
    for n in watch:
        y = para(x, y, w, [(n["id"] + ":", True), (n["res"], False)], owner) + mm(1.6)
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.0)})
    return y


def draw_clusters_table(x, y, w):
    """Per cluster: how many nodes, and how they split over rings 2 and 3."""
    owner = "table"
    y0 = y
    y = heading(x, y, "Nodes per cluster", owner, w) + mm(6.2)
    st, sb, sm = ST["body"], ST["num"], ST["small_b"]
    c2, c3, c4 = x + w - mm(33.0), x + w - mm(16.5), x + w
    for cx, t in ((c2, "Ring 2"), (c3, "Ring 3"), (c4, "Nodes")):
        CV.text(cx, y, t, sm, anchor="end", owner=owner)
    y += mm(5.8)
    for g in CLUSTERS:
        r2 = sum(1 for n in RING2 if NODE[n]["g"] == g)
        r3 = sum(1 for n in RING3 if NODE[n]["g"] == g)
        extra = sum(1 for n in ISLANDS if NODE[n]["g"] == g)
        CV.text(x, y, CLUSTER_LABEL[g], st, owner=owner)
        CV.text(c2, y, str(r2), sb, anchor="end", owner=owner)
        CV.text(c3, y, str(r3), sb, anchor="end", owner=owner)
        CV.text(c4, y, f"{r2 + r3 + extra}" + ("*" if extra else ""), sb, anchor="end", owner=owner)
        y += mm(5.7)
    CV.add(f'<path d="M{n2(x)} {n2(y - mm(3.7))}H{n2(x + w)}" stroke="{RULE}" stroke-width="2.4"/>')
    y += mm(0.8)
    CV.text(x, y, f"All, with the {USER} at the centre", ST["body_b"], owner=owner)
    CV.text(c2, y, str(len(RING2)), sb, anchor="end", owner=owner)
    CV.text(c3, y, str(len(RING3)), sb, anchor="end", owner=owner)
    CV.text(c4, y, str(len(N)), sb, anchor="end", owner=owner)
    y += mm(5.6)
    if ISLANDS:
        y = para(x, y, w, [(f"* counts {ISLANDS[0]}, drawn as the shield.", False)], owner, "small", "small_b")
    CV.boxes.append({"id": owner, "x0": x, "y0": y0 - mm(3.8), "x1": x + w, "y1": y - mm(2.0)})
    return y


def draw_footer():
    owner = "footer"
    st, sb = ST["foot"], ST["foot_b"]
    y1 = PH - MARGIN - 2 * st.lh - mm(0.6)
    CV.add(f'<path d="M{n2(X0)} {n2(y1 - mm(6.6))}H{n2(X1)}" stroke="{NAVY}" stroke-width="3.2"/>')
    y = y1
    for line in FOOTER:
        CV.text(X0, y, line, st, owner=owner)
        y += st.lh
    note = ["A wheel shows structure, not connections.",
            f"The {len(E)} links between these nodes are",
            "in the interactive JARVIS map."]
    y = y1
    for i, line in enumerate(note):
        CV.text(X1, y, line, sb if i == 0 else st, anchor="end", owner=owner)
        y += st.lh
    CV.boxes.append({"id": owner, "x0": X0, "y0": y1 - mm(7.4), "x1": X1, "y1": PH - MARGIN + mm(1.6)})


def draw_page():
    draw_header()
    top = mm(62.0)
    draw_how_to_read(X0, top, mm(98.0))
    draw_anatomy(X1 - mm(98.0), top, mm(98.0))
    # the band under the wheel: four columns; the outer two start higher, in the corners the circle leaves free
    gap = mm(12.0)
    wo, wi = mm(132.0), mm(136.0)
    c1, c2 = X0, X0 + wo + gap
    c3 = c2 + wi + gap
    c4 = c3 + wi + gap
    y_in = WCY + R_OUT + mm(13.0)
    y_out = WCY + mm(249.0)
    yb = draw_shield(c1, y_out, wo)
    draw_watch(c1, yb + mm(12.0), wo)
    draw_licence_key(c2, y_in, wi)
    yb = draw_tag_key(c3, y_in, wi)
    draw_integration(c3, yb + mm(9.5), wi)
    yb = draw_credits(c4, y_out, X1 - c4)
    draw_clusters_table(c4, yb + mm(12.0), X1 - c4)
    draw_footer()


# ═════════════════════════════════════════════════════════════════════════════
#  12. BUILD AND SVG ASSEMBLY
# ═════════════════════════════════════════════════════════════════════════════
def build() -> Canvas:
    global CV
    build_styles()
    LOGOS.symbols.clear()
    LOGOS.defs.clear()
    CV = Canvas()
    draw_wheel()
    draw_page()
    return CV


def font_faces(cv: Canvas) -> str:
    """Subset every Inter face to the characters on the poster and embed it, so that a browser shows the SVG as
    laid out even where Inter is not installed. (librsvg and editors use the installed font.)"""
    from fontTools import subset
    out = []
    for (family, weight), chars in sorted(cv.glyphs.items()):
        opts = subset.Options()
        opts.flavor = "woff"
        opts.layout_features = ["*"]
        opts.notdef_outline = True
        opts.name_IDs = [1, 2, 4, 6]
        font = subset.load_font(str(FONTS.paths[(family, weight)]), opts)
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(sorted(chars)) + " ")
        sub.subset(font)
        buf = io.BytesIO()
        subset.save_font(font, buf, opts)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        out.append(f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
                   f"src:url(data:font/woff;base64,{b64}) format('woff')}}")
    return "\n".join(out)


def render_svg(cv: Canvas, embed_fonts: bool = True) -> str:
    desc = (f"A1 portrait poster: a segmented radial map (a cheese wheel) of Microsoft AI. {STAMP}. "
            f"Generated by build_wheel.py from index.html and Microsoft_Copilot_Architecture_Map.md. "
            f"{len(N)} nodes in {len(CLUSTERS)} clusters. Set in Inter: the subsets a browser needs are embedded; "
            f"install Inter 4 before editing the text in a drawing program. 10 units = 1 mm.")
    rules = [font_faces(cv)] if embed_fonts else []
    rules.append(f"text{{font-family:{FONT_STACK};fill:{INK}}}")
    rules += [st.css() for st in ST.values()]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="594mm" height="841mm" viewBox="0 0 {n2(PW)} {n2(PH)}" '
           f'font-family="{FONT_STACK}">',
           f"<title>{esc(TITLE)}. Version {VERSION}, {esc(EDITION)}</title>",
           f"<desc>{esc(desc)}</desc>",
           "<style>" + "\n".join(rules) + "</style>",
           "<defs>" + "".join(LOGOS.defs) + "</defs>",
           f'<rect id="page" width="{n2(PW)}" height="{n2(PH)}" fill="{PAGE}"/>']
    out.extend(cv.parts)
    out.append("</svg>")
    return "\n".join(out)


# ═════════════════════════════════════════════════════════════════════════════
#  13. CHECKS
# ═════════════════════════════════════════════════════════════════════════════
def check_data(cv: Canvas, svg: str) -> list[str]:
    bad = list(cv.problems)
    # every node id of index.html is on the poster exactly once
    ids = collections.Counter(html.unescape(m) for m in re.findall(r'data-node="([^"]*)"', svg))
    for n in N:
        if cv.placed[n["id"]] != 1:
            bad.append(f"node drawn {cv.placed[n['id']]} times: {n['id']}")
        if ids[n["id"]] != 1:
            bad.append(f"node id appears {ids[n['id']]} times in the SVG: {n['id']}")
    for k in set(ids) | set(cv.placed):
        if k not in NODE:
            bad.append(f"unknown node drawn: {k}")
    # the hierarchy: one ring per node, leaves under their parent
    if sorted(RING2 + RING3 + ISLANDS + [USER]) != sorted(NODE):
        bad.append("the rings do not partition the nodes")
    for n in RING3:
        if PARENT[n] not in RING2 or NODE[PARENT[n]]["g"] != NODE[n]["g"]:
            bad.append(f"ring-3 node without a ring-2 parent in its cluster: {n}")
    # names: every node's name is printed by its own cell
    by_owner = collections.defaultdict(list)      # every string a node's cell or panel carries
    names = collections.defaultdict(list)         # the name itself (its lines, or its glyphs where it is curved)
    for it in cv.items:
        if it["kind"] in ("text", "glyph"):
            by_owner[it["owner"]].append(it["s"])
            if it["role"] == "name":
                names[it["owner"]].append(it["s"])
    squash = lambda t: re.sub(r"\s", "", t.replace(NBSP, " "))
    for n in N:
        if n["id"] in cv.cells and n["id"] != USER:
            if squash("".join(names.get(n["id"], []))) != squash(n["id"]):
                bad.append(f"name not printed in its cell as written in the source: {n['id']}")
        elif squash(n["id"]) not in squash("".join(by_owner.get("node:" + n["id"], []) + by_owner.get("core", []))):
            bad.append(f"name not printed: {n['id']}")
    for g in CLUSTERS:                              # ring 1 names every cluster, once
        if squash("".join(names.get("cluster:" + g, []))) != squash(CLUSTER_LABEL[g]):
            bad.append(f"cluster name not printed in ring 1: {CLUSTER_LABEL[g]}")
    if len(cv.wedges) != len(CLUSTERS):
        bad.append("ring 1 does not hold one wedge per cluster")
    # licence: every wheel node carries a cap with exactly its licence tags; the data attribute agrees
    for nid in WHEEL:
        want = licence_keys(nid)
        if cv.capped.get(nid, []) != want:
            bad.append(f"licence cap differs from the source: {nid}")
        m = re.search(r'data-node="' + re.escape(esc(nid)) + r'"[^>]*data-licence="([^"]*)"', svg)
        if not m or m.group(1).split() != want:
            bad.append(f"licence attribute differs from the source: {nid}")
        tags = [it["s"] for it in cv.items if it["owner"] == nid and it["kind"] == "pill"]
        for t in status_tags(nid):
            if STATUS[t].upper() not in tags:
                bad.append(f"status tag missing: {nid} / {STATUS[t]}")
        if NODE[nid]["res"] and "WATCH" not in tags:
            bad.append(f"watch marker missing: {nid}")
        if NODE[nid]["planned"] and TO_BUILD.upper() not in tags:
            bad.append(f"to-build tag missing: {nid}")
        if SHOW_INTEGRATION and nid in INT and INTT[INT[nid]][0] not in tags:
            bad.append(f"integration tag missing: {nid}")
    # a self-contained, script-free file
    if re.search(r"<script|<foreignObject|javascript:", svg, flags=re.I):
        bad.append("the SVG contains a script or foreign object")
    if re.search(r"\son[a-z]+\s*=", svg):
        bad.append("the SVG contains an event handler attribute")
    for m in re.finditer(r'(?:xlink:)?href="([^"]*)"', svg):
        v = m.group(1)
        if not (v.startswith("#") or v.startswith("data:image/png;base64,")):
            bad.append(f"external reference in the SVG: {v[:60]}")
    for m in re.finditer(r"url\(([^)]*)\)", svg):
        v = m.group(1).strip("'\"")
        if not (v.startswith("#") or v.startswith("data:font/woff;base64,")):
            bad.append(f"external url() in the SVG: {v[:60]}")
    if re.search(r"@import", svg):
        bad.append("the SVG pulls in an outside stylesheet")
    # Alex's rules
    body = re.sub(r"<style>.*?</style>|<defs>.*?</defs>", "", svg, flags=re.S)
    words = " ".join(re.findall(r">([^<>]+)<", body) + re.findall(r'aria-label="([^"]*)"', body) + cv.printed)
    words = html.unescape(words).replace(f"Built with {BUILT_WITH}", "")
    for pat in MODEL_NAME_PATTERNS:
        m = re.search(pat, words)
        if m:
            bad.append(f"a specific model is named: {m.group(0)}")
    if any(EDP in (a, b) for a, b, _ in E):
        bad.append("Enterprise Data Protection must have no links")
    if EDP in cv.cells:
        bad.append("Enterprise Data Protection must not sit inside a wedge")
    if any("residency" in n["id"].lower() for n in N):
        bad.append("there must be no data-residency node")
    if "Sovereignty" in NODE and NODE["Sovereignty"]["g"] != "foundry":
        bad.append("Sovereignty must belong to Foundry")
    printed = " ".join(cv.printed)
    flat = re.sub(r"\s+", " ", printed)
    for req in [TITLE, STAMP] + FOOTER + ["1 credit = US$0.01", "JARVIS"]:
        if req not in flat and shown(req, ST["h"]) not in flat:
            bad.append(f"required text missing: {req[:60]}")
    edp_words = re.sub(r"\s+", "", NODE[EDP]["d"])
    if edp_words not in re.sub(r"\s+", "", "".join(by_owner.get("node:" + EDP, []))):
        bad.append("Enterprise Data Protection is not in Alex's wording")
    smallest = min(st.size for st in ST.values()) / pt(1)
    if smallest < MIN_PT - 1e-6:
        bad.append(f"text smaller than {MIN_PT} pt: {smallest:.2f} pt")
    return bad


def _sat(P, Q, eps):
    """Do two convex polygons overlap by more than eps? (separating axis test)"""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            ln = math.hypot(nx, ny)
            if ln < 1e-9:
                continue
            nx, ny = nx / ln, ny / ln
            pp = [nx * x + ny * y for x, y in P]
            qq = [nx * x + ny * y for x, y in Q]
            if max(pp) - eps <= min(qq) or max(qq) - eps <= min(pp):
                return False
    return True


def check_geometry(cv: Canvas) -> list[str]:
    bad = []
    page = (MARGIN - mm(1.6), mm(9.0), PW - MARGIN + mm(1.6), PH - mm(9.0))
    boxes = {b["id"]: b for b in cv.boxes}
    # 1 nothing leaves its segment: every footprint of a node lies in its own cell, clear of the cap and the sides
    for it in cv.items:
        owner, zone, poly = it["owner"], it["zone"], it["poly"]
        for x, y in poly:
            if not (page[0] <= x <= page[2] and page[1] <= y <= page[3]):
                bad.append(f"outside the page margins: {owner}: {it['s'][:40]}")
                break
        if zone is None:
            b = boxes.get(owner)
            if b and not b.get("shaped") and not all(b["x0"] - 0.6 <= x <= b["x1"] + 0.6 and b["y0"] - 0.6 <= y <= b["y1"] + 0.6 for x, y in poly):
                bad.append(f"text outside its panel: {owner}: {it['s'][:40]}")
            if any(math.hypot(x - WCX, y - WCY) < R_OUT + mm(2.5) for x, y in poly):
                bad.append(f"text on the wheel: {owner}: {it['s'][:40]}")
            continue
        if zone[0] == "label":
            cell = cv.cells.get(owner) or cv.wedges.get(str(owner).split(":", 1)[-1])
            lo = zone[1] if len(zone) > 1 else cell.r0
            hi = zone[2] if len(zone) > 2 else cell.r1 - cell.cap
            if not cell.holds(poly, mm(0.5), lo + mm(0.8), hi - mm(0.5)):
                bad.append(f"overflows its segment: {owner}: {it['kind']} {it['s'][:40]}")
        elif zone[0] == "cap":
            cell = cv.cells[owner]
            if not cell.holds(poly, mm(0.3), zone[1] + mm(0.2), zone[2] - mm(0.2)):
                bad.append(f"cap letter overflows its cap: {owner}: {it['s']}")
        elif zone[0] == "ring":
            if not all(zone[1] + mm(1.0) <= math.hypot(x - WCX, y - WCY) <= zone[2] - mm(1.0) for x, y in poly):
                bad.append(f"overflows the centre ring: {it['s'][:40]}")
        elif zone[0] == "disc":
            if not all(math.hypot(x - WCX, y - WCY) <= zone[1] - mm(1.0) for x, y in poly):
                bad.append(f"overflows the centre: {it['s'][:40]}")
    # 2 no overlaps: text, glyphs, tags, logos and cap letters never sit on one another
    its = cv.items
    bounds = []
    for it in its:
        xs = [p[0] for p in it["poly"]]
        ys = [p[1] for p in it["poly"]]
        bounds.append((min(xs), min(ys), max(xs), max(ys)))
    order = sorted(range(len(its)), key=lambda i: bounds[i][0])
    for ai, i in enumerate(order):
        a, ba = its[i], bounds[i]
        for j in order[ai + 1:]:
            bb = bounds[j]
            if bb[0] >= ba[2]:
                break
            if bb[1] >= ba[3] or bb[3] <= ba[1]:
                continue
            b = its[j]
            if a["grp"] == b["grp"]:
                continue
            if a["owner"] == b["owner"] and {a["kind"], b["kind"]} == {"pill", "text"} and a["s"] == b["s"]:
                continue                                   # a tag and the word inside it
            if a["kind"] == "glyph" and b["kind"] == "glyph" and a["owner"] == b["owner"] and a["st"] == b["st"]:
                # two glyphs of one curved line lean on each other's boxes; lines of one label must stay apart
                ra = math.hypot(sum(p[0] for p in a["poly"]) / 4 - WCX, sum(p[1] for p in a["poly"]) / 4 - WCY)
                rb = math.hypot(sum(p[0] for p in b["poly"]) / 4 - WCX, sum(p[1] for p in b["poly"]) / 4 - WCY)
                if abs(ra - rb) < mm(1.0):
                    continue
            if _sat(a["poly"], b["poly"], mm(0.25)):
                bad.append(f"overlap: {a['owner']} '{a['s'][:30]}' / {b['owner']} '{b['s'][:30]}'")
    # 3 the panels keep clear of the wheel and of each other, and stay on the page
    bs = cv.boxes
    for b in bs:
        if not (page[0] <= b["x0"] and b["x1"] <= page[2] and page[1] <= b["y0"] and b["y1"] <= page[3]):
            bad.append(f"panel outside the page margins: {b['id']}")
        if not b.get("shaped"):
            nx = min(max(WCX, b["x0"]), b["x1"])
            ny = min(max(WCY, b["y0"]), b["y1"])
            if math.hypot(nx - WCX, ny - WCY) < R_OUT + mm(4.0):
                bad.append(f"panel too close to the wheel: {b['id']}")
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            if a["x0"] < b["x1"] - 1 and b["x0"] < a["x1"] - 1 and a["y0"] < b["y1"] - 1 and b["y0"] < a["y1"] - 1:
                bad.append(f"panels overlap: {a['id']} / {b['id']}")
    # 4 the wheel itself: cells keep to their rings, the rim keeps to the page
    if WCX - R_OUT < MARGIN - 0.01 or WCX + R_OUT > PW - MARGIN + 0.01 or WCY + R_OUT > PH - MARGIN:
        bad.append("the wheel leaves the page margins")
    spans = sorted((c.p0, c.p1) for c in cv.cells.values() if c.kind in ("leaf", "solo"))
    for (a0, a1), (b0, b1) in zip(spans, spans[1:]):
        if abs(a1 - b0) > 1e-6:
            bad.append("the outer ring has a gap or an overlap between cells")
    if spans and abs((spans[-1][1] - spans[0][0]) - 360.0) > 1e-6:
        bad.append("the outer ring does not close")
    for nid, c in cv.cells.items():
        if c.kind in ("leaf", "hub", "solo") and c.width_at(c.r0) < mm(4.0):
            bad.append(f"cell too narrow at its inner end: {nid}")
    return bad


def check_rendered(cv: Canvas) -> list[str]:
    """Read every character back out of the PDF and compare where each line of text starts and ends with the plan."""
    if not OUT_PDF.exists():
        return ["the PDF is missing: rendered-text check not run"]
    try:
        import pdfplumber
    except Exception:
        return ["pdfplumber is not installed: rendered-text check not run"]
    k = 25.4 / 72.0 * U
    with pdfplumber.open(str(OUT_PDF)) as pdf:
        page = pdf.pages[0]
        ph = float(page.height)
        chars = []
        for c in page.chars:
            m = c.get("matrix")
            if not m or not c.get("text") or not c["text"].strip():
                continue
            ang = math.degrees(math.atan2(-m[1], m[0]))          # PDF y runs up; page y runs down
            adv = float(c.get("adv", 0.0)) * math.hypot(m[0], m[1])       # adv is in em; the matrix carries the size
            chars.append((m[4] * k, (ph - m[5]) * k, ang, c["text"], adv * k))
    if len(chars) < 500:
        return [f"only {len(chars)} characters found in the PDF"]
    grid = collections.defaultdict(list)
    cell_sz = mm(10.0)
    for ch in chars:
        grid[(int(ch[0] // cell_sz), int(ch[1] // cell_sz))].append(ch)
    bad, worst, checked = [], 0.0, 0
    for it in cv.items:
        if it["kind"] != "text" or it["origin"] is None or len(it["s"].replace(" ", "")) < 2:
            continue
        ox, oy = it["origin"]
        a = math.radians(it["angle"])
        dx, dy = math.cos(a), math.sin(a)
        ln = it["len"]
        want = it["s"].replace(" ", "").replace(NBSP, "")
        found = []
        seen = set()
        steps = int(ln // cell_sz) + 2
        for sidx in range(steps + 1):
            px, py = ox + dx * ln * sidx / steps, oy + dy * ln * sidx / steps
            for gx in (-1, 0, 1):
                for gy in (-1, 0, 1):
                    key = (int(px // cell_sz) + gx, int(py // cell_sz) + gy)
                    if key in seen:
                        continue
                    seen.add(key)
                    for ch in grid.get(key, ()):
                        along = (ch[0] - ox) * dx + (ch[1] - oy) * dy
                        off = -(ch[0] - ox) * dy + (ch[1] - oy) * dx
                        dang = (ch[2] - it["angle"] + 180.0) % 360.0 - 180.0
                        if abs(off) < mm(0.35) and -mm(0.8) <= along <= ln + mm(0.8) and abs(dang) < 1.0:
                            found.append((along, ch[3], ch[4]))
        found.sort()
        got = "".join(c for _, c, _ in found)
        if got != want and want in got:                    # a neighbour on the same line: keep the run itself
            i0 = max(range(len(got) - len(want) + 1), key=lambda i: (got[i:i + len(want)] == want, -abs(found[i][0])))
            found = found[i0:i0 + len(want)]
            got = "".join(c for _, c, _ in found)
        if got != want:
            bad.append(f"text not found as planned in the PDF: '{it['s'][:40]}' (found '{got[:40]}')")
            continue
        checked += 1
        dev = max(abs(found[0][0]), abs(found[-1][0] + found[-1][2] - ln))
        worst = max(worst, dev)
        if dev > mm(0.3) + abs(ST[it["st"]].ls):
            bad.append(f"rendered text is {dev / U:.2f} mm off its planned extent: '{it['s'][:40]}'")
    cv.rendered = (checked, len(chars), worst)
    return bad


# ═════════════════════════════════════════════════════════════════════════════
#  14. EXPORT AND MAIN
# ═════════════════════════════════════════════════════════════════════════════
def export(svg: str, png_long_edge=2400):
    if not shutil.which("rsvg-convert"):
        raise SystemExit("rsvg-convert (librsvg) is needed for the PDF and the PNG preview")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(OUT_PDF), str(OUT_SVG)], check=True)
    subprocess.run(["rsvg-convert", "-h", str(png_long_edge), "-a", "-b", "white", "-o", str(OUT_PNG), str(OUT_SVG)], check=True)
    try:
        import pikepdf
        with pikepdf.open(str(OUT_PDF), allow_overwriting_input=True) as pdf:
            pdf.docinfo["/Title"] = TITLE
            pdf.docinfo["/Subject"] = f"A1 poster. {STAMP}."
            pdf.docinfo["/Author"] = "Built from the Copilot Architectural Brain by Alex"
            pdf.docinfo["/Keywords"] = "Microsoft Copilot, Microsoft 365 Copilot, Copilot Studio, Foundry, licensing, cheese wheel"
            pdf.save(str(OUT_PDF))
    except Exception as ex:  # pragma: no cover
        print("note: PDF properties not written:", ex)


def print_tree():
    for g in CLUSTERS:
        r2 = ring2_order(g)
        print(f"\n{CLUSTER_LABEL[g]}  ({sum(1 for n in N if n['g'] == g)} nodes)")
        for h in r2:
            tag = "hub" if LEAVES[h] else "on its own"
            print(f"  ring 2  {h}  [{tag}; {LINKS[h]} links; {' '.join(NODE[h]['lic']) or 'no tag'}]")
            for k in LEAVES[h]:
                print(f"      ring 3  {k}  [{' '.join(NODE[k]['lic']) or 'no tag'}]")
    print(f"\ncentre: {USER}; shield: {', '.join(ISLANDS)}")
    print(f"ring 2: {len(RING2)} nodes ({sum(1 for h in RING2 if LEAVES[h])} hubs with leaves, "
          f"{sum(1 for h in RING2 if not LEAVES[h])} on their own); ring 3: {len(RING3)} nodes")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="run the geometry and rendered-text checks; fail on any problem")
    ap.add_argument("--svg-only", action="store_true", help="write the SVG only")
    ap.add_argument("--tree", action="store_true", help="print the derived hierarchy")
    ap.add_argument("--no-embed-fonts", action="store_true", help="leave the Inter subsets out of the SVG")
    args = ap.parse_args()

    if args.tree:
        print_tree()
    cv = build()
    svg = render_svg(cv, embed_fonts=not args.no_embed_fonts)
    OUT_SVG.write_text(svg, encoding="utf-8")
    print(STAMP)
    print(f"fonts: Inter via {FONTS.shaper}; smallest text {min(s.size for s in ST.values()) / pt(1):.1f} pt")
    print(f"wheel: radius {R_OUT / U:.0f} mm, {cv.total_slots:g} slots of {cv.unit:.3f} degrees; "
          f"{len(RING2)} nodes in ring 2, {len(RING3)} in ring 3, the {USER} at the centre, {len(ISLANDS)} shield")
    print(f"wrote {OUT_SVG.name} ({len(svg) / 1024:.0f} kB)")

    bad = check_data(cv, svg)
    print(f"nodes: {len(N)} in the source, {sum(1 for n in N if cv.placed[n['id']] == 1)} drawn exactly once")
    if not args.svg_only:
        export(svg)
        print(f"wrote {OUT_PDF.name}, {OUT_PNG.name}")
    if args.check:
        geo = check_geometry(cv)
        print(f"geometry: {len(cv.items)} footprints (text lines, glyphs, tags, logos, cap letters) in {len(cv.cells)} cells "
              f"and {len(cv.boxes)} panels checked")
        bad += geo
        if not args.svg_only:
            bad += check_rendered(cv)
            if hasattr(cv, "rendered"):
                c, w, worst = cv.rendered
                print(f"rendered: {c} text lines matched against {w} characters in the PDF; largest deviation {worst / U:.2f} mm")
    if bad:
        print(f"\n{len(bad)} PROBLEM(S)")
        for b in bad[:80]:
            print("  -", b)
        if len(bad) > 80:
            print(f"  ... and {len(bad) - 80} more")
        print("\nCHECKS FAILED")
        return 1
    print("\nCHECKS PASSED" + ("" if args.check else " (data checks only; add --check for the geometry checks)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
