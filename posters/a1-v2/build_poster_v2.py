#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_poster_v2.py - generator for the "Copilot Architectural Brain" A1 poster, version 2.

Sources of truth (re-read on every run; no node, edge, tag or description is retyped here):
    ../../index.html                              G (clusters), L (licence and status tags), N (nodes),
                                                  E (edges), LOGO (logo file and size per node)
    ../../Microsoft_Copilot_Architecture_Map.md   the brain: the two harness tables, the fact-check date
    ../../logos/                                  logo files, embedded into the SVG

Outputs (this folder; the version 1 files one level up are never touched):
    Copilot_Architectural_Brain_A1_v2.svg           self-contained SVG: real text, logos and font subsets
                                                    embedded, no scripts, no external links
    Copilot_Architectural_Brain_A1_v2.pdf           A1 portrait, vector (rsvg-convert)
    Copilot_Architectural_Brain_A1_v2_preview.png   2400 px on the long edge
    Copilot_Architectural_Brain_A1_v2_edges.csv     how each source edge is shown on the poster

Usage:
    python3 build_poster_v2.py            build everything and run the data checks
    python3 build_poster_v2.py --check    also run the geometry checks (text overflow, box overlap, connectors)
                                          and read the text back out of the PDF; exit code 1 on any problem
    python3 build_poster_v2.py --svg-only write the SVG only
    python3 build_poster_v2.py --report   print the layout tree with natural and given heights
    python3 build_poster_v2.py --scale 1  force the type scale instead of fitting it to the page

A new edition: change VERSION / EDITION / BUILT_WITH below and run again. Everything else follows the sources.

The page
    A1 portrait, read top to bottom: header and key, then the nine clusters as numbered regions in reading order
    (1 User, 2 Copilot app, 3 Copilot in Microsoft 365 apps, 4 Copilot Studio and Power Platform, 5 Data sources
    and Microsoft IQ, 6 Model choice, 7 Foundry, 8 Admin and security, 9 Hybrid intelligence).
    Every box is coloured by how it is paid for (stripe, tint and a named chip per tag); status tags are outlined
    chips. The type scale of the map is fitted so that the regions exactly fill the page.

How the poster shows the graph (every edge of E in exactly one way; the script asserts it)
    nesting     a box in another box's tray is linked to that box; the two overlapping frames of regions 6 and 7
                put the providers that are in both in the overlap
    arrow       a link between two neighbouring boxes; several arrows into one box share a trunk
    user rail   the User's five links: a rail down the left margin with a branch into each entry point
    link tag    "-> Work IQ (5)" inside a box is a link to a box elsewhere; the number is the target's region
    Dashed means "to confirm"; a black corner flag and a WATCH note mark the research flags.

Where to look in this file
     2  presentation rules (labels, the no-model-names rule, words kept together)
     4  palette, type scale, metrics
     8  layout engine (rows, stacks, node cards, hubs with trays)
     9  special blocks (harness grid, credit figure, shield, the model/Foundry band, user bar)
    10  the trees: which node sits where, and TUNE, the widths that were tuned for tight packing
    11  header, key, footer        12  connectors        14  checks

Units: the SVG viewBox is 5940 x 8410, so 10 units = 1 mm and 1 pt = 3.5278 units.
"""
from __future__ import annotations

import argparse
import ast
import base64
import collections
import csv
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
#  EDITION STAMP
# ─────────────────────────────────────────────────────────────────────────────
VERSION = "2.0"
EDITION = "December 2026"
BUILT_WITH = "Claude Fable 5.2"

TITLE = "Copilot Architectural Brain"
SUBTITLE = "How Microsoft AI fits together: Copilot first, plus Foundry"
LICENCE_LINE = ("CC BY 4.0. Built from the Copilot Architectural Brain by Alex. Microsoft logos and product names "
                "are trademarks of Microsoft and are not covered by this licence.")
DISCLAIMER = "An independent community project, not affiliated with or endorsed by Microsoft."
SOURCE_LINE = "Source of truth: the Copilot Architectural Brain notes, fact-checked {date}."

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC_HTML = ROOT / "map" / "index.html"
SRC_MD = ROOT / "brain" / "Microsoft_Copilot_Architecture_Map.md"
LOGO_DIR = ROOT / "map" / "logos"
STEM = "Copilot_Architectural_Brain_A1_v2"
OUT_SVG = HERE / f"{STEM}.svg"
OUT_PDF = HERE / f"{STEM}.pdf"
OUT_PNG = HERE / f"{STEM}_preview.png"
OUT_CSV = HERE / f"{STEM}_edges.csv"

U = 10.0                      # units per millimetre
PW, PH = 594 * U, 841 * U     # A1 portrait


def mm(v: float) -> float:
    return v * U


def pt(v: float) -> float:
    return v * 25.4 / 72.0 * U


# ═════════════════════════════════════════════════════════════════════════════
#  1. SOURCE DATA
# ═════════════════════════════════════════════════════════════════════════════
def load_graph(path: Path):
    """Parse G, L, N, E and LOGO out of the page script of index.html."""
    src = path.read_text(encoding="utf-8")
    js = src.split("<script>")[-1].split("</script>")[0]
    gblock = js.split("const G={", 1)[1].split("};", 1)[0]
    G = {k: {"n": n, "c": c} for k, n, c in re.findall(r"(\w+):\{n:'([^']*)',c:'([^']*)'\}", gblock)}
    lblock = js.split("const L={", 1)[1].split("};", 1)[0]
    L = {k: (n, c) for k, n, c in re.findall(r"(\w+):\['([^']*)','([^']*)'\]", lblock)}
    nblock = js.split("const N=[", 1)[1].split("].map(", 1)[0]
    N = []
    for r in ast.literal_eval("[" + nblock + "]"):
        r = list(r) + [0] * (6 - len(r))
        N.append({"id": r[0], "g": r[1], "d": r[2], "lic": list(r[3]) if r[3] else [],
                  "res": r[4] or "", "planned": bool(r[5])})
    eblock = js.split("const E=`", 1)[1].split("`", 1)[0]
    E = []
    for s in eblock.split("|"):
        tbc = s.endswith("*")
        a, b = s.rstrip("*").split(">")
        E.append((a, b, tbc))
    LOGO = json.loads(js.split("const LOGO=", 1)[1].split(",LS=", 1)[0])
    ORD = ast.literal_eval(js.split("const ORD=", 1)[1].split(";", 1)[0])
    return G, L, N, E, LOGO, ORD


def load_tables(path: Path):
    """Every markdown table in the brain, as lists of rows."""
    tables, cur = [], []
    for ln in path.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            cur.append(cells)
        elif cur:
            tables.append(cur)
            cur = []
    if cur:
        tables.append(cur)
    return tables


G, L, N, E, LOGO, ORD = load_graph(SRC_HTML)
NODE = {n["id"]: n for n in N}
EDGESET = {(a, b) for a, b, _ in E}
TBC = {(a, b) for a, b, t in E if t}
BRAIN = SRC_MD.read_text(encoding="utf-8")
TABLES = load_tables(SRC_MD)
_m = re.search(r"^Last updated:\s*(\d{1,2} \w+ \d{4})", BRAIN, flags=re.M)
FACT_CHECKED = _m.group(1) if _m else EDITION
HARNESS_TABLE = next(t for t in TABLES if len(t[0]) == 4 and "Microsoft Copilot" in t[0])
CAPABILITY_TABLE = next(t for t in TABLES if t[0][0] == "Capability")

# Region number of every cluster, in reading order.
REGION_NUM = {"core": 1, "app": 2, "m365": 3, "studio": 4, "data": 5, "models": 6, "foundry": 7, "admin": 8, "hybrid": 9}
REGION_LABEL = {k: G[k]["n"] for k in G}
REGION_LABEL.update({"m365": "Copilot in Microsoft 365 apps", "studio": "Copilot Studio and Power Platform",
                     "data": "Data sources and Microsoft IQ"})

# ═════════════════════════════════════════════════════════════════════════════
#  2. PRESENTATION RULES (no facts are added; wording comes from the sources)
# ═════════════════════════════════════════════════════════════════════════════
# Display label where the node id is an internal short form.
LABEL = {
    "Copilot in M365 Apps": "Copilot in Microsoft 365 Apps",
    "M365 Copilot (channel)": "Microsoft 365 Copilot (channel)",
    "Credits: Models": "Models", "Credits: Context": "Context",
    "Credits: Tools": "Tools", "Credits: Runtime": "Runtime",
}

# Alex's rule: no specific premium model is named anywhere. These edits are applied to the source text and
# reported; the check below fails if a model name still gets through.
REDACT = [
    ("Mistral Large 4 is rolling out", "a Mistral model is rolling out"),
    (", such as MAI Code 1.1 Flash", ""),
]
MODEL_NAME_PATTERNS = [r"Mistral Large", r"\bMAI[ -]", r"GPT-?\d", r"\bo\d-(mini|preview|pro)", r"Claude (Opus|Sonnet|Haiku)",
                       r"\bSonnet\b", r"\bOpus\b", r"\bHaiku\b", r"Grok[ -]\d", r"\bPhi-\d", r"\bGemini\b",
                       r"DeepSeek[- ][RV]\d", r"\bCodex\b", r"Llama[ -]\d", r"Command R"]

# Words that must stay together on one line.
NBSP = "\u00a0"
_KEEP = [r"(Microsoft) (365)", r"(Agent) (365)", r"(Dynamics) (365)", r"(Windows) (11)", r"(Copilot\+) (PC)",
         r"(Work|Web|Fabric|Foundry|Microsoft) (IQ)", r"(Plan) (1)", r"(16) (GB)", r"(40\+) (TOPS)", r"(20) (hours)",
         r"(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December)",
         r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})",
         r"(E3|E5|E7) (or)\b"]


def tidy(text: str) -> str:
    for a, b in REDACT:
        text = text.replace(a, b)
    text = re.sub(r"(?<=\w)'(?=\w)", "\u2019", text)        # typographic apostrophes
    for pat in _KEEP[:-1]:
        text = re.sub(pat, lambda m: m.group(1) + NBSP + m.group(2), text)
    return text


def label_of(nid: str) -> str:
    return LABEL.get(nid, nid)


def region_of(nid: str) -> int:
    return DRAWN_REGION.get(nid, REGION_NUM[NODE[nid]["g"]])


# A node drawn in another cluster's frame (see the models and Foundry band).
DRAWN_REGION = {"DeepSeek": 7}

# ═════════════════════════════════════════════════════════════════════════════
#  3. FONTS AND TEXT MEASUREMENT
# ═════════════════════════════════════════════════════════════════════════════
FONT_DIRS = ["/usr/share/fonts", "/usr/local/share/fonts", str(Path.home() / ".fonts"),
             str(Path.home() / ".local/share/fonts"), "/Library/Fonts", str(Path.home() / "Library/Fonts"),
             "C:/Windows/Fonts"]
FONT_FILES = {
    ("Inter", 400): "Inter-Regular.otf", ("Inter", 500): "Inter-Medium.otf", ("Inter", 600): "Inter-SemiBold.otf",
    ("Inter", 700): "Inter-Bold.otf", ("Inter", 800): "Inter-ExtraBold.otf",
    ("Inter Display", 500): "InterDisplay-Medium.otf", ("Inter Display", 600): "InterDisplay-SemiBold.otf", ("Inter Display", 700): "InterDisplay-Bold.otf",
    ("Inter Display", 800): "InterDisplay-ExtraBold.otf",
}
FONT_STACK = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_STACK_DISPLAY = "'Inter Display', Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
CAP = 1490 / 2048        # Inter cap height / em
ASC = 0.76               # top of ascenders above the baseline, em (for bounding boxes)
DESC_ = 0.22             # bottom of descenders below the baseline, em


class Fonts:
    def __init__(self):
        from PIL import ImageFont, features
        index = {}
        for d in FONT_DIRS:
            p = Path(d)
            if p.is_dir():
                for f in p.rglob("*.otf"):
                    index.setdefault(f.name, f)
                for f in p.rglob("*.ttf"):
                    index.setdefault(f.name, f)
        engine = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
        self.shaper = "raqm" if features.check("raqm") else "basic"
        self.faces, self.paths = {}, {}
        missing = []
        for key, name in FONT_FILES.items():
            if name in index:
                self.faces[key] = ImageFont.truetype(str(index[name]), 1000, layout_engine=engine)
                self.paths[key] = index[name]
            else:
                missing.append(name)
        if missing:
            raise SystemExit("Inter font files not found: " + ", ".join(missing) +
                             "\nInstall Inter 4 (rsms.me/inter); the layout is measured with it.")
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


def tw(text: str, st: Style) -> float:
    if st.caps:
        text = text.upper()
    return FONTS.width(text, st.family, st.weight, st.size, st.ls)


def base(st: Style, lh: float | None = None) -> float:
    """Baseline offset from the top of a line box so that the cap height sits centred in it."""
    lh = st.lh if lh is None else lh
    return (lh + CAP * st.size) / 2.0


def _split_long(word: str, st: Style, width: float) -> list[str]:
    """Break a single word that is wider than the column at hyphens or slashes."""
    parts = re.split(r"(?<=[-/])", word)
    out, cur = [], ""
    for p in parts:
        if cur and tw(cur + p, st) > width:
            out.append(cur)
            cur = p
        else:
            cur += p
    out.append(cur)
    return out


_WRAP_CACHE: dict = {}


def _wrap_exact(text: str, st: Style, width: float, first_indent: float) -> list[str]:
    lines, cur = [], ""
    avail = width - first_indent
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if tw(trial, st) <= avail:
            cur = trial
            continue
        if cur:
            lines.append(cur)
            avail = width
        cur = word
        if tw(cur, st) > avail:
            bits = _split_long(cur, st, avail)
            lines.extend(bits[:-1])
            cur = bits[-1]
            avail = width
    lines.append(cur)
    return lines


def wrap(text: str, st: Style, width: float, first_indent: float = 0.0) -> list[str]:
    """Greedy word wrap on measured widths; avoids leaving one very short word on the last line.
    Line breaks are found from cached word widths, then every line is measured exactly."""
    key = (text, st.name, round(st.size, 3), round(width, 1), round(first_indent, 1))
    hit = _WRAP_CACHE.get(key)
    if hit is not None:
        return hit
    sp = tw(" ", st)
    lines, cur, cw = [], [], 0.0
    avail = width - first_indent
    margin = 1.5
    ok = True
    for word in text.split(" "):
        ww = tw(word, st)
        if ww > width - margin:
            ok = False
            break
        need = ww if not cur else cw + sp + ww
        if need <= avail - margin:
            cur.append(word)
            cw = need
        else:
            if cur:
                lines.append(" ".join(cur))
                avail = width
            cur, cw = [word], ww
    if ok:
        lines.append(" ".join(cur))
        for i, ln in enumerate(lines):
            if tw(ln, st) > (width - first_indent if i == 0 else width) + 0.01:
                ok = False
                break
    if not ok:
        lines = _wrap_exact(text, st, width, first_indent)
    if len(lines) >= 2 and " " in lines[-2]:            # widow control
        last = lines[-1]
        if " " not in last and len(last) <= 6:
            head, tail = lines[-2].rsplit(" ", 1)
            cand = tail + " " + last
            if tw(cand, st) <= width and tw(head, st) >= 0.45 * width:
                lines[-2], lines[-1] = head, cand
    _WRAP_CACHE[key] = lines
    return lines


# ═════════════════════════════════════════════════════════════════════════════
#  4. PALETTE, STYLES AND METRICS
# ═════════════════════════════════════════════════════════════════════════════
INK = "#0D1626"
NAVY = "#0F2347"
TEXT = "#243347"
MUTED = "#56667A"
RULE = "#BAC4D0"
RULE_L = "#DADFE6"
PAGE = "#FFFFFF"
REGION_BG = "#EDF0F4"
TRAY = ["#FFFFFF", "#F5F7FA"]
HEAD_NEUTRAL = "#E9EDF2"
WATCH = "#0D1626"
SHIELD = "#17803D"
SHIELD_TINT = "#E6F4EA"

# Print versions of the colours in L, one hue family each, same families as the interactive map.
LIC = {
    "m365":    {"solid": "#2B6FE3", "tint": "#E7EFFD", "head": "#DAE7FC", "edge": "#A9C4F5", "on": "#FFFFFF", "chip": "M365 COPILOT"},
    "credits": {"solid": "#F2A71B", "tint": "#FEF3D3", "head": "#FDECBB", "edge": "#EBCB78", "on": "#3A2800", "chip": "CREDITS"},
    "foundry": {"solid": "#E04646", "tint": "#FDE9E7", "head": "#FBDCD9", "edge": "#F1AFAB", "on": "#FFFFFF", "chip": "AZURE"},
    "chat":    {"solid": "#129C78", "tint": "#DDF4EB", "head": "#CDEEE1", "edge": "#9ED8C4", "on": "#FFFFFF", "chip": "CHAT (BASIC)"},
    "sep":     {"solid": "#6B7F93", "tint": "#E8ECF0", "head": "#DDE3E9", "edge": "#B5C1CD", "on": "#FFFFFF", "chip": "SEPARATE"},
    "cpc":     {"solid": "#EC7A1C", "tint": "#FDEDDD", "head": "#FBE0C8", "edge": "#F2C196", "on": "#FFFFFF", "chip": "COPILOT+ PC"},
}
STATUS = {
    "frontier": {"solid": "#7A4BDA", "chip": "FRONTIER"},
    "preview":  {"solid": "#C92C8A", "chip": "PRIVATE PREVIEW"},
    "us":       {"solid": "#0D1626", "chip": "US ONLY"},
    "miq":      {"solid": "#0A84A0", "chip": "MICROSOFT IQ"},
}
NONE_STRIPE = "#D9DEE5"
NONE_EDGE = "#C2CBD6"

SCALE = 1.0
ST: dict[str, Style] = {}
K: dict[str, float] = {}


MIN_PT = 7.0


def build_styles(scale: float):
    """Type scale. Sizes in points. The map styles scale together so the page can be fitted exactly,
    but never below MIN_PT; page furniture has fixed sizes."""
    global SCALE
    SCALE = scale
    ST.clear()
    K.clear()

    def add(name, size, weight=400, fill=TEXT, ls=0.0, fam="Inter", lh=1.3, caps=False, fixed=False):
        sz = size if fixed else max(MIN_PT, size * scale)
        ST[name] = Style(name, pt(sz), weight, fill, ls, fam, lh, caps)

    # page furniture (fixed sizes)
    add("title", 82, 800, NAVY, -0.022, "Inter Display", 1.0, fixed=True)
    add("subtitle", 16.5, 500, TEXT, -0.004, "Inter Display", 1.2, fixed=True)
    add("stats", 9.6, 600, MUTED, 0.02, lh=1.3, fixed=True)
    add("stamp_v", 23, 800, NAVY, -0.012, "Inter Display", 1.0, fixed=True)
    add("stamp", 10.6, 600, NAVY, 0.0, lh=1.32, fixed=True)
    add("leg_h", 8.2, 800, NAVY, 0.09, lh=1.3, caps=True, fixed=True)
    add("leg", 8.6, 400, TEXT, lh=1.32, fixed=True)
    add("leg_b", 8.6, 700, INK, lh=1.32, fixed=True)
    add("leg_s", 7.6, 400, MUTED, lh=1.3, fixed=True)
    add("foot", 8.6, 400, TEXT, lh=1.42, fixed=True)
    add("foot_b", 8.6, 700, INK, lh=1.42, fixed=True)
    add("user_t", 15.5, 800, "#FFFFFF", 0.0, "Inter Display", 1.0, fixed=True)
    add("user_d", 9.6, 400, "#DCE6F5", lh=1.3, fixed=True)
    add("user_n", 11.5, 800, NAVY, lh=1.0, fixed=True)
    add("user_c", 7.4, 700, "#B7C6E0", 0.1, lh=1.0, caps=True, fixed=True)
    add("chip", 7.0, 700, "#FFFFFF", 0.035, lh=1.0, caps=True, fixed=True)
    add("badge", 7.0, 800, "#FFFFFF", 0.0, lh=1.0, fixed=True)
    # the map
    add("eyebrow", 10.2, 800, NAVY, 0.075, lh=1.2, caps=True)
    add("eyenum", 12.0, 800, "#FFFFFF", 0.0, lh=1.0)
    add("t_main", 18.5, 700, INK, -0.012, "Inter Display", 1.12)
    add("t_sub", 12.4, 700, INK, -0.004, lh=1.2)
    add("t_node", 10.4, 600, INK, 0.0, lh=1.22)
    add("t_mini", 9.4, 600, INK, 0.0, lh=1.22)
    add("desc", 8.7, 400, TEXT, lh=1.28)
    add("d_main", 9.0, 400, TEXT, lh=1.3)
    add("tag", 7.6, 500, INK, 0.0, lh=1.0)
    add("tag_m", 7.6, 400, MUTED, 0.0, lh=1.0)
    add("cap", 7.2, 700, MUTED, 0.1, lh=1.0, caps=True)
    add("note", 8.2, 400, TEXT, lh=1.28)
    add("note_b", 8.2, 700, INK, lh=1.28)
    add("lf", 7.5, 400, MUTED, lh=1.0)
    add("lf_b", 7.1, 700, MUTED, 0.08, lh=1.0, caps=True)
    add("td", 8.2, 400, TEXT, lh=1.26)
    add("td_b", 8.2, 600, INK, lh=1.26)
    add("fig", 20, 800, "#5E4100", -0.01, "Inter Display", 1.0)
    add("fig_s", 8.2, 500, "#5E4100", lh=1.28)

    s = scale
    K.update(
        gap=mm(2.2), pad_region=mm(3.0), pad_main=mm(2.6), pad_sub=mm(2.1),
        band=mm(2.3), padx=mm(2.2) * s, pady=mm(1.75) * s,
        r_region=mm(4.0), r_main=mm(3.0), r_sub=mm(2.2), r_card=mm(1.5),
        chip_h=mm(3.4), chip_px=mm(1.05), chip_gap=mm(0.9), chip_r=mm(0.75),
        pill_h=mm(3.8) * max(s, 0.94), pill_gap=mm(1.2), pill_row=mm(4.45) * max(s, 0.94),
        badge_d=mm(3.0), arrow_w=mm(2.0) * max(s, 0.94),
        logo_L=mm(19.0), logo_M=mm(14.5), logo_s={"main": mm(9.0), "sub": mm(7.0), "leaf": mm(5.6), "mini": mm(4.4)},
        eye_d=mm(6.6) * s, flag=mm(4.2),
        stroke=2.2, stroke_card=1.8,
    )


# ═════════════════════════════════════════════════════════════════════════════
#  5. SVG PRIMITIVES AND THE DRAWING REGISTRY
# ═════════════════════════════════════════════════════════════════════════════
def n2(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(s) -> str:
    return html.escape(str(s), quote=True).replace(NBSP, "&#160;")



def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


class Canvas:
    """Collects SVG fragments in paint order plus everything the checks need to know."""

    def __init__(self):
        self.parts: list[str] = []        # main paint order (regions, trays, cards and their text)
        self.over: list[str] = []         # connectors, painted after every box
        self.texts: list[dict] = []       # every text line: bbox, string, style, owner
        self.boxes: list[dict] = []       # every box: kind, id, rect, parent
        self.conns: list[dict] = []       # every connector: points, edge keys, ends
        self.shown: dict = {}             # edge -> how it is shown
        self.owner: list[str] = []        # stack of node ids while drawing
        self.geo: dict = {}               # node id -> {'frame': rect, 'head': rect}
        self.placed = collections.Counter()
        self.glyphs = collections.defaultdict(set)   # (family, weight) -> characters printed

    # -- low level -----------------------------------------------------------
    def add(self, s: str):
        self.parts.append(s)

    def text(self, x, y, s, st: Style, anchor="start", fill=None, sink=None, check=True):
        """One line of text with its baseline at y."""
        shown = s.upper() if st.caps else s
        w = tw(s, st)
        vis = w - st.ls if st.ls > 0 else w
        x0 = x if anchor == "start" else (x - vis if anchor == "end" else x - vis / 2.0)
        xa = x if anchor == "start" else x0          # always emit start-anchored text: exact with letter-spacing
        attr = f' style="fill:{fill}"' if fill else ""
        self.glyphs[(st.family, st.weight)].update(shown)
        frag = f'<text class="{st.name}" x="{n2(xa)}" y="{n2(y)}"{attr}>{esc(shown)}</text>'
        (self.parts if sink is None else sink).append(frag)
        if check:
            self.texts.append({"x0": x0, "x1": x0 + vis, "y0": y - ASC * st.size, "y1": y + DESC_ * st.size,
                               "s": shown, "st": st.name, "owner": self.owner[-1] if self.owner else None,
                               "clip": None})
        return w

    def box(self, kind, bid, x, y, w, h, parent=None):
        self.boxes.append({"kind": kind, "id": bid, "x0": x, "y0": y, "x1": x + w, "y1": y + h, "parent": parent})


CV: Canvas = None  # set in build()


def rr(x, y, w, h, tl=0.0, tr=0.0, br=0.0, bl=0.0) -> str:
    """Path of a rectangle with a radius per corner."""
    tl, tr, br, bl = (min(r, w / 2, h / 2) for r in (tl, tr, br, bl))
    d = [f"M{n2(x + tl)} {n2(y)}", f"H{n2(x + w - tr)}"]
    if tr:
        d.append(f"A{n2(tr)} {n2(tr)} 0 0 1 {n2(x + w)} {n2(y + tr)}")
    d.append(f"V{n2(y + h - br)}")
    if br:
        d.append(f"A{n2(br)} {n2(br)} 0 0 1 {n2(x + w - br)} {n2(y + h)}")
    d.append(f"H{n2(x + bl)}")
    if bl:
        d.append(f"A{n2(bl)} {n2(bl)} 0 0 1 {n2(x)} {n2(y + h - bl)}")
    d.append(f"V{n2(y + tl)}")
    if tl:
        d.append(f"A{n2(tl)} {n2(tl)} 0 0 1 {n2(x + tl)} {n2(y)}")
    return "".join(d) + "Z"


def stripe(x, y, h, d0, d1, r_top, r_bot) -> str:
    """A vertical band between offsets d0..d1 from the left edge of a box whose left corners are rounded."""
    def ty(d, r):
        return 0.0 if d >= r or r <= 0 else r - math.sqrt(max(0.0, r * r - (r - d) ** 2))

    p = [f"M{n2(x + d0)} {n2(y + ty(d0, r_top))}"]
    if d0 < r_top:
        dm = min(d1, r_top)
        p.append(f"A{n2(r_top)} {n2(r_top)} 0 0 1 {n2(x + dm)} {n2(y + ty(dm, r_top))}")
    p.append(f"L{n2(x + d1)} {n2(y + ty(d1, r_top))}")
    p.append(f"L{n2(x + d1)} {n2(y + h - ty(d1, r_bot))}")
    if d0 < r_bot:
        dm = min(d1, r_bot)
        p.append(f"L{n2(x + dm)} {n2(y + h - ty(dm, r_bot))}")
        p.append(f"A{n2(r_bot)} {n2(r_bot)} 0 0 1 {n2(x + d0)} {n2(y + h - ty(d0, r_bot))}")
    else:
        p.append(f"L{n2(x + d0)} {n2(y + h)}")
    return "".join(p) + "Z"


def colour_keys(n) -> list[str]:
    """The tags that colour a box, in the interactive map's own order (ORD)."""
    return [k for k in ORD if k in n["lic"] and k in LIC]


def chip_keys(n) -> list[str]:
    return colour_keys(n) + [k for k in ("frontier", "preview", "us", "miq") if k in n["lic"]]


def stripes(x, y, h, keys, r_top, r_bot) -> str:
    band = K["band"]
    if not keys:
        return f'<path d="{stripe(x, y, h, 0, band * 0.5, r_top, r_bot)}" fill="{NONE_STRIPE}"/>'
    n = len(keys)
    out = []
    for i, k in enumerate(keys):
        out.append(f'<path d="{stripe(x, y, h, band * i / n, band * (i + 1) / n, r_top, r_bot)}" fill="{LIC[k]["solid"]}"/>')
    return "".join(out)


def tint_of(n, head=False) -> tuple[str, str]:
    """Fill and edge colour of a node: the tint of its first colouring tag (a shade deeper for hub headers)."""
    ks = colour_keys(n)
    if ks:
        return LIC[ks[0]]["head" if head else "tint"], LIC[ks[0]]["edge"]
    return (HEAD_NEUTRAL if head else "#FFFFFF"), NONE_EDGE


def arrow_glyph(x, y, w, colour, dashed=False) -> str:
    """Small right-pointing arrow, w wide, centred on y."""
    h = w * 0.36
    sw = max(1.6, w * 0.105)
    dash = f' stroke-dasharray="{n2(w * 0.16)} {n2(w * 0.13)}"' if dashed else ""
    return (f'<path d="M{n2(x)} {n2(y)}H{n2(x + w - sw)}" stroke="{colour}" stroke-width="{n2(sw)}" fill="none"{dash}/>'
            f'<path d="M{n2(x + w - h * 1.15)} {n2(y - h)}L{n2(x + w)} {n2(y)}L{n2(x + w - h * 1.15)} {n2(y + h)}" '
            f'stroke="{colour}" stroke-width="{n2(sw)}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')


def badge(cx, cy, num, d=None, sink=None, fill=NAVY, st="badge") -> None:
    d = K["badge_d"] if d is None else d
    s = ST[st]
    tgt = CV.parts if sink is None else sink
    tgt.append(f'<circle cx="{n2(cx)}" cy="{n2(cy)}" r="{n2(d / 2)}" fill="{fill}"/>')
    CV.text(cx, cy + CAP * s.size / 2, str(num), s, anchor="middle", sink=sink, check=False)


# -- logos ---------------------------------------------------------------------
class LogoStore:
    """Loads each logo once, embeds it as a <symbol> (PNG as base64, SVG inlined with prefixed ids)."""

    def __init__(self):
        self.symbols: dict[str, tuple[str, float]] = {}   # file -> (symbol id, aspect w/h)
        self.defs: list[str] = []

    def get(self, file: str):
        if Path(file).name == "copilot.svg":
            raise SystemExit("svg/copilot.svg is the old Copilot design; the map must point at copilot-icon.png")
        if file not in self.symbols:
            sid = "lg-" + slug(Path(file).stem)
            path = LOGO_DIR / file
            if path.suffix.lower() == ".png":
                aspect = self._png(sid, path)
            else:
                aspect = self._svg(sid, path)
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
        vb = root.get("viewBox")
        if not vb:
            vb = f'0 0 {root.get("width")} {root.get("height")}'
        vx, vy, vw, vh = (float(v) for v in vb.replace(",", " ").split())
        # inline simple class rules (one logo ships a <style> block), then drop the style element
        rules = {}
        for stl in root.iter(ns + "style"):
            for sel, body in re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", stl.text or ""):
                rules[sel] = [tuple(x.strip() for x in decl.split(":", 1)) for decl in body.split(";") if ":" in decl]
            stl.getparent().remove(stl)
        ids = {el.get("id") for el in root.iter() if el.get("id")}
        pre = sid + "-"

        def fix(v: str) -> str:
            v = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{pre}{m.group(1)})" if m.group(1) in ids else m.group(0), v)
            return v

        for el in root.iter():
            if not isinstance(el.tag, str):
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
                if a.lower().startswith("on"):
                    del el.attrib[a]
                    continue
                if a == "id":
                    el.attrib[a] = pre + v
                elif a.endswith("href"):
                    if v.startswith("#"):
                        del el.attrib[a]
                        el.set("href", "#" + pre + v[1:])
                    else:
                        raise SystemExit(f"logo {path.name} carries an external reference: {v[:40]}")
                else:
                    el.attrib[a] = fix(v)
        inner = "".join(etree.tostring(ch, encoding="unicode") for ch in root)
        inner = re.sub(r'\sxmlns(:\w+)?="[^"]*"', "", inner)
        inner = re.sub(r">\s+<", "><", inner).strip()
        fill = root.get("fill")
        gopen = f'<g fill="{fill}">' if fill else "<g>"
        self.defs.append(f'<symbol id="{sid}" viewBox="{n2(vx)} {n2(vy)} {n2(vw)} {n2(vh)}">{gopen}{inner}</g></symbol>')
        return vw / vh

    def use(self, file: str, x, y, size) -> str:
        """Place a logo inside a size x size box, centred, keeping its aspect ratio."""
        sid, aspect = self.get(file)
        w, h = (size, size / aspect) if aspect >= 1 else (size * aspect, size)
        return (f'<use href="#{sid}" x="{n2(x + (size - w) / 2)}" y="{n2(y + (size - h) / 2)}" '
                f'width="{n2(w)}" height="{n2(h)}"/>')


LOGOS = LogoStore()

# ═════════════════════════════════════════════════════════════════════════════
#  6. INLINE ATOMS: licence chips, link tags, region badges
# ═════════════════════════════════════════════════════════════════════════════
class Chip:
    def __init__(self, key: str):
        self.key = key
        self.spec = LIC.get(key) or STATUS[key]
        self.solid = key in LIC
        self.w = tw(self.spec["chip"], ST["chip"]) - ST["chip"].ls + 2 * K["chip_px"]
        self.h = K["chip_h"]

    def draw(self, x, y):
        st = ST["chip"]
        c = self.spec["solid"]
        if self.solid:
            CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(self.w)}" height="{n2(self.h)}" rx="{n2(K["chip_r"])}" fill="{c}"/>')
            fill = self.spec["on"]
        else:
            CV.add(f'<rect x="{n2(x + 1)}" y="{n2(y + 1)}" width="{n2(self.w - 2)}" height="{n2(self.h - 2)}" '
                   f'rx="{n2(K["chip_r"])}" fill="#FFFFFF" stroke="{c}" stroke-width="2"/>')
            fill = c
        CV.text(x + K["chip_px"], y + (self.h + CAP * st.size) / 2, self.spec["chip"], st, fill=fill)


class Pill:
    """Link tag: arrow, target name, region badge. Dashed when the link is to confirm."""

    def __init__(self, src: str, dst: str, tbc: bool, prefix: str = "", edges=None, suffix: str = ""):
        self.src, self.dst, self.tbc, self.prefix, self.suffix = src, dst, tbc, prefix, suffix
        self.edges = edges or [(src, dst)]
        self.num = region_of(dst)
        st, sm = ST["tag"], ST["tag_m"]
        self.h = K["pill_h"]
        self.px = self.h * 0.36
        self.g = self.h * 0.22
        self.wp = tw(prefix, sm) + self.g * 1.4 if prefix else 0.0
        self.wt = tw(label_of(dst), st)
        self.ws = (tw("to confirm", sm) + self.g * 1.2) if tbc else 0.0
        self.wx = (tw(suffix, sm) + self.g * 1.2) if suffix else 0.0
        self.w = self.px + self.wp + K["arrow_w"] + self.g + self.wt + self.g + K["badge_d"] + self.ws + self.wx + self.px * 0.55

    def draw(self, x, y):
        st, sm = ST["tag"], ST["tag_m"]
        h = self.h
        cy = y + h / 2
        if self.tbc:
            CV.add(f'<rect x="{n2(x + 1)}" y="{n2(y + 1)}" width="{n2(self.w - 2)}" height="{n2(h - 2)}" rx="{n2(h / 2 - 1)}" '
                   f'fill="#FFFFFF" stroke="{WATCH}" stroke-width="2.4" stroke-dasharray="7 5"/>')
        else:
            CV.add(f'<rect x="{n2(x + 1)}" y="{n2(y + 1)}" width="{n2(self.w - 2)}" height="{n2(h - 2)}" rx="{n2(h / 2 - 1)}" '
                   f'fill="#FFFFFF" fill-opacity="0.82" stroke="#8D9AAB" stroke-width="1.8"/>')
        cx = x + self.px
        by = cy + CAP * st.size / 2
        if self.prefix:
            CV.text(cx, by, self.prefix, sm)
            cx += self.wp
        CV.add(arrow_glyph(cx, cy, K["arrow_w"], INK, dashed=self.tbc))
        cx += K["arrow_w"] + self.g
        CV.text(cx, by, label_of(self.dst), st)
        cx += self.wt + self.g
        badge(cx + K["badge_d"] / 2, cy, self.num)
        cx += K["badge_d"]
        if self.tbc:
            CV.text(cx + self.g * 1.2, by, "to confirm", sm)
            cx += self.ws
        if self.suffix:
            CV.text(cx + self.g * 1.2, by, self.suffix, sm)
        for e in self.edges:
            CV.shown.setdefault(e, []).append(("tag" if len(self.edges) == 1 and not self.prefix else "group tag", self.src))


class Word:
    """A run of text used as an atom in a flow."""

    def __init__(self, s: str, st: str, gap_after: float | None = None):
        self.s, self.st = s, ST[st]
        self.w = tw(s, self.st)
        self.h = K["pill_h"]
        self.gap_after = gap_after

    def draw(self, x, y):
        CV.text(x, y + (self.h + CAP * self.st.size) / 2, self.s, self.st)


class Badge:
    def __init__(self, num, fill="#5F6F84"):
        self.num, self.fill = num, fill
        self.w = K["badge_d"]
        self.h = K["pill_h"]
        self.gap_after = K["pill_h"] * 0.22

    def draw(self, x, y):
        badge(x + self.w / 2, y + self.h / 2, self.num, fill=self.fill)


class Group:
    """Several atoms that stay together on one line."""

    def __init__(self, atoms, gap_after=None):
        self.atoms = atoms
        self.h = max(a.h for a in atoms)
        self.w = sum(a.w for a in atoms) + sum((a.gap_after or 0.0) for a in atoms[:-1])
        self.gap_after = gap_after

    def draw(self, x, y):
        for a in self.atoms:
            a.draw(x, y)
            x += a.w + (a.gap_after or 0.0)


def flow(atoms, width, gap_x, row_h):
    """Lay atoms out left to right, wrapping. Returns [(atom, x, y)], total height."""
    out, x, y = [], 0.0, 0.0
    prev_gap = 0.0
    for a in atoms:
        if out and x + prev_gap + a.w > width + 0.01:
            x, y, prev_gap = 0.0, y + row_h, 0.0
        x += prev_gap if x > 0 else 0.0
        out.append((a, x, y))
        x += a.w
        ga = getattr(a, "gap_after", None)
        prev_gap = gap_x if ga is None else ga
    return out, (y + row_h if out else 0.0)


# ═════════════════════════════════════════════════════════════════════════════
#  7. EDGE PLAN: which edge is shown how (filled by plan_edges once the trees exist)
# ═════════════════════════════════════════════════════════════════════════════
NEST: set = set()                       # frozenset({hub, child}) for every box drawn in a hub's tray
TAGS: dict = collections.defaultdict(list)      # node -> [(target, tbc)] shown as link tags
GROUP_TAGS: dict = collections.defaultdict(list)  # host node -> [(prefix, target, [edges])]
LINKED_FROM: dict = collections.defaultdict(list)  # node -> [(source, tbc)] for the "linked from" line
PLAN: dict = {}                         # edge -> planned kind

RAIL_EDGES = [(a, b) for a, b, _ in E if a == "User"]      # the User's links ride the rail
NUMBER_WORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
# Links drawn as arrows between neighbours: edge -> routing hints (see draw_connectors).
ARROWS: dict = {}
# Several boxes sharing one link tag, hosted by their hub: host -> (prefix, target, members)
GROUPS = {
    "Harness Types": ("All three", "Data Sources",
                      ["Standard Harness", "Microsoft Copilot Harness", "Customer Conversation Harness"]),
    "Microsoft Agents": ("Sales, Service and Finance", "Dynamics 365",
                         ["Copilot for Sales", "Copilot for Service", "Copilot for Finance"]),
}
TAG_SUFFIX = {("Foundry Model Catalogue", "Agents (Studio)"): "only, for now"}
LINKED_FROM_SHOW = {"Model Choice", "Work IQ", "Data Sources", "Agents"}   # hubs that list what links to them
OVERFLOW: list = []          # (node, text, by how much): anything laid out wider than its column
SQUEEZED: list = []          # (item, natural height, given height)


def plan_edges(nest_pairs, declared_nonlinks=()):
    NEST.clear(); TAGS.clear(); GROUP_TAGS.clear(); LINKED_FROM.clear(); PLAN.clear()
    NEST.update(nest_pairs)
    problems = []
    for pair in NEST:
        a, b = tuple(pair)
        if (a, b) not in EDGESET and (b, a) not in EDGESET and pair not in declared_nonlinks:
            problems.append(f"nesting implies a link that is not in the data: {a} / {b}")
    grouped = {}
    for host, (prefix, target, members) in GROUPS.items():
        edges = [(m, target) for m in members]
        if all(e in EDGESET for e in edges):
            GROUP_TAGS[host].append((prefix, target, edges))
            for e in edges:
                grouped[e] = host
        else:
            problems.append(f"group tag {host}: an edge is missing in the data")
    for a, b, tbc in E:
        e = (a, b)
        if frozenset(e) in NEST:
            PLAN[e] = "nest"
        elif e in RAIL_EDGES:
            PLAN[e] = "rail"
        elif e in ARROWS:
            PLAN[e] = "arrow"
        elif e in grouped:
            PLAN[e] = "group tag"
            LINKED_FROM[b].append((a, tbc))
        else:
            PLAN[e] = "tag"
            TAGS[a].append((b, tbc))
            LINKED_FROM[b].append((a, tbc))
    for a in TAGS:
        TAGS[a].sort(key=lambda t: (region_of(t[0]), [n["id"] for n in N].index(t[0])))
    for e in ARROWS:
        if e not in EDGESET:
            problems.append(f"arrow declared for a link that is not in the data: {e}")
    return problems


# ═════════════════════════════════════════════════════════════════════════════
#  8. LAYOUT ENGINE (width comes down, height comes up, spare height is shared)
# ═════════════════════════════════════════════════════════════════════════════
class Item:
    grow = 1.0
    name = ""

    def __init__(self):
        self._nat = {}
        self.x = self.y = self.w = self.h = 0.0

    def nat(self, w: float) -> float:
        k = round(w, 1)
        if k not in self._nat:
            self._nat[k] = self.natural(w)
        return self._nat[k]

    def natural(self, w: float) -> float:
        raise NotImplementedError

    def place(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        need = self.nat(w)
        if h < need - 0.6:
            SQUEEZED.append((self.label(), need, h))
        self.arrange()

    def arrange(self):
        pass

    def draw(self):
        pass

    def kids(self) -> list["Item"]:
        return []

    def walk(self):
        yield self
        for k in self.kids():
            yield from k.walk()

    def direct_nodes(self):
        """Node ids drawn directly in this subtree, not descending into other hubs' trays."""
        out = []
        for k in self.kids():
            out.extend(k.direct_nodes())
        return out

    def label(self) -> str:
        return self.name or type(self).__name__


class V(Item):
    """Vertical stack."""

    def __init__(self, items, gap=None, grow=None, name=""):
        super().__init__()
        self.items = [i for i in items if i is not None]
        self.gap = gap
        self.name = name
        if grow is not None:
            self.grow = grow

    def _gaps(self):
        g = K["gap"] if self.gap is None else self.gap
        n = max(0, len(self.items) - 1)
        return list(g) if isinstance(g, (list, tuple)) else [g] * n

    def kids(self):
        return self.items

    def natural(self, w):
        return sum(i.nat(w) for i in self.items) + sum(self._gaps())

    def arrange(self):
        gaps = self._gaps()
        nats = [i.nat(self.w) for i in self.items]
        extra = self.h - (sum(nats) + sum(gaps))
        tot = sum(i.grow for i in self.items)
        y = self.y
        for idx, (i, nh) in enumerate(zip(self.items, nats)):
            hh = nh + (extra * i.grow / tot if tot > 0 and extra > 0 else 0.0)
            i.place(self.x, y, self.w, hh)
            y += hh + (gaps[idx] if idx < len(gaps) else 0.0)

    def draw(self):
        for i in self.items:
            i.draw()


class R(Item):
    """Horizontal row. widths: numbers above 20 are millimetres, the rest are shares of what is left.
    balance=True shifts width between the shared columns until the tallest one is as short as it can be."""

    def __init__(self, items, widths=None, gap=None, name="", top=False, balance=False, minw=44.0):
        super().__init__()
        self.items = [i for i in items if i is not None]
        self.widths = widths or [1] * len(self.items)
        assert len(self.widths) == len(self.items), "widths do not match items"
        self.gap = gap
        self.name = name
        self.top = top
        self.balance = balance
        self.minw = mm(minw)
        self._bal = {}

    def _gaps(self):
        g = K["gap"] if self.gap is None else self.gap
        n = max(0, len(self.items) - 1)
        return list(g) if isinstance(g, (list, tuple)) else [g] * n

    def cols(self, w):
        gaps = self._gaps()
        flex = [i for i, v in enumerate(self.widths) if v <= 20]
        fixed = sum(mm(v) for v in self.widths if v > 20)
        shares = sum(self.widths[i] for i in flex)
        rest = w - fixed - sum(gaps)
        out = [mm(v) if v > 20 else rest * v / shares for v in self.widths]
        if not self.balance or len(flex) < 2:
            return out
        key = round(w, 1)
        if key in self._bal:
            return self._bal[key]
        q = mm(1.0)
        ws = [math.floor(out[i] / q) * q for i in flex]
        ws[-1] += rest - sum(ws)
        hs = [self.items[i].nat(wi) for i, wi in zip(flex, ws)]
        best = max(hs)
        step = max(q, round(rest * 0.04 / q) * q)
        for _ in range(90):
            t = max(range(len(ws)), key=lambda j: hs[j])
            moved = False
            for sidx in sorted(range(len(ws)), key=lambda j: hs[j]):
                if sidx == t or ws[sidx] - step < self.minw:
                    continue
                trial = ws[:]
                trial[t] += step
                trial[sidx] -= step
                th = hs[:]
                th[t] = self.items[flex[t]].nat(trial[t])
                th[sidx] = self.items[flex[sidx]].nat(trial[sidx])
                if max(th) < best - 0.5:
                    ws, hs, best, moved = trial, th, max(th), True
                    break
            if not moved:
                if step <= q:
                    break
                step = max(q, round(step / 2 / q) * q)
        for i, wi in zip(flex, ws):
            out[i] = wi
        self._bal[key] = out
        return out

    def kids(self):
        return self.items

    def natural(self, w):
        return max(i.nat(cw) for i, cw in zip(self.items, self.cols(w)))

    def arrange(self):
        gaps = self._gaps()
        x = self.x
        for idx, (i, cw) in enumerate(zip(self.items, self.cols(self.w))):
            i.place(x, self.y, cw, i.nat(cw) if self.top else self.h)
            x += cw + (gaps[idx] if idx < len(gaps) else 0.0)

    def draw(self):
        for i in self.items:
            i.draw()


def grid(items, cols, gap=None, widths=None):
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    out = []
    for r in rows:
        r = list(r) + [Blank()] * (cols - len(r))
        out.append(R(r, widths=widths, gap=gap))
    return V(out, gap=gap)


class Blank(Item):
    def __init__(self, h=0.0, grow=1.0):
        super().__init__()
        self.hh = h
        self.grow = grow

    def natural(self, w):
        return self.hh


class Cap(Item):
    """Small caps caption above a group of boxes."""
    grow = 0.0

    def __init__(self, s: str, note: str = ""):
        super().__init__()
        self.s, self.note = s, note

    def natural(self, w):
        return ST["cap"].size * 1.25

    def draw(self):
        st = ST["cap"]
        wcap = CV.text(self.x, self.y + CAP * st.size + st.size * 0.1, self.s, st)
        if self.note:
            CV.text(self.x + wcap + mm(1.6), self.y + CAP * st.size + st.size * 0.1, self.note, ST["lf"])


# -- the identity block of a node (logo, title, licence chips, description, link tags) ---------------------
LEVEL = {
    "main": {"t": "t_main", "d": "d_main", "gap": 1.5},
    "sub":  {"t": "t_sub", "d": "desc", "gap": 0.9},
    "leaf": {"t": "t_node", "d": "desc", "gap": 0.6},
    "mini": {"t": "t_mini", "d": None, "gap": 0.0},
}


class Head:
    def __init__(self, nid, level="leaf", eyebrow=None, split=None, extra=None, show_desc=True,
                 big_logo=True, desc_cols=1, chips_below=False):
        if nid not in NODE:
            raise SystemExit(f'build_regions places "{nid}", but index.html has no node with that id')
        self.nid, self.level, self.eyebrow, self.split, self.extra = nid, level, eyebrow, split, extra
        self.show_desc, self.big_logo, self.desc_cols, self.chips_below = show_desc, big_logo, desc_cols, chips_below
        self._lay = {}

    # layout: returns (ops, height); ops are (kind, x, y, payload...)
    def lay(self, W):
        key = round(W, 1)
        if key in self._lay:
            return self._lay[key]
        n = NODE[self.nid]
        lv = LEVEL[self.level]
        st_t = ST[lv["t"]]
        st_d = ST[lv["d"]] if lv["d"] else None
        ops = []
        flagged = bool(n["res"])
        # zone A carries the identity and the description; zone B (optional, to the right) notes and links
        wa, zb = W, None
        if self.split and W - mm(self.split) >= mm(34):
            wa = mm(self.split)
            zb = (wa + mm(5.0), W - wa - mm(5.0))
        y = 0.0
        if self.eyebrow:
            num, lab = self.eyebrow
            se = ST["eyebrow"]
            xe = K["eye_d"] + mm(1.8)
            lines = wrap(lab, se, wa - xe)
            bh = max(K["eye_d"], len(lines) * se.lh)
            ops.append(("eyenum", K["eye_d"] / 2, K["eye_d"] / 2, num))
            off = (K["eye_d"] - se.lh) / 2 if len(lines) == 1 else 0.0
            for i, ln in enumerate(lines):
                ops.append(("text", xe, off + i * se.lh + base(se), ln, se, None))
            y += bh + mm(2.4)
        y_id = y
        logo = LOGO.get(self.nid)
        block = inline = 0.0
        if logo and self.level != "mini":
            if logo[1] == "Large" and self.big_logo:
                block = K["logo_L"]
            elif logo[1] == "Medium" and self.big_logo:
                block = K["logo_M"]
            else:
                inline = K["logo_s"][self.level]
        elif logo:
            inline = K["logo_s"]["mini"]
        x0 = block + mm(2.8) if block else 0.0
        xt = x0 + (inline + mm(1.5) if inline else 0.0)
        Wt = wa - (K["flag"] * 0.9 if (flagged and not zb) else 0.0)
        tl = wrap(label_of(self.nid), st_t, Wt - xt)
        chips = [Chip(k) for k in chip_keys(n)]
        cw = sum(c.w for c in chips) + K["chip_gap"] * (len(chips) - 1) if chips else 0.0
        th = len(tl) * st_t.lh
        same = bool(chips) and not self.chips_below and xt + tw(tl[-1], st_t) + mm(2.0) + cw <= Wt
        crows, ch = [], 0.0
        cgap = mm(0.8)
        if chips and not same:
            crows, ch = flow(chips, wa - x0, K["chip_gap"], K["chip_h"] + cgap)
            ch -= cgap
        group_h = th if (same or not chips) else th + cgap + ch
        gap_td = mm(lv["gap"]) * SCALE
        desc = tidy(n["d"]) if (self.show_desc and st_d is not None and self.level != "mini") else ""
        # a big logo: the description runs beside it when there is room, and wraps under it if it is long
        beside, around = [], None
        if block and desc and wa - x0 >= mm(44):
            lb = wrap(desc, st_d, wa - x0)
            nfit = math.ceil(max(0.0, block - group_h - gap_td) / st_d.lh - 0.15)
            if len(lb) <= nfit + 1:
                beside = lb
            elif nfit >= 3:
                beside = lb[:nfit]
                around = wrap(" ".join(lb[nfit:]), st_d, wa)
        ytop = y + (block - group_h) / 2 if (block and group_h < block and not beside) else y
        if block:
            ops.append(("logo", 0.0, y, block))
        if inline:
            ops.append(("logo", x0, ytop + (st_t.lh - inline) / 2, inline))
        for i, ln in enumerate(tl):
            ops.append(("text", xt, ytop + i * st_t.lh + base(st_t), ln, st_t, None))
        if chips:
            if same:
                cx = Wt - cw
                cy = ytop + (len(tl) - 1) * st_t.lh + (st_t.lh - K["chip_h"]) / 2
                for c in chips:
                    ops.append(("atom", cx, cy, c))
                    cx += c.w + K["chip_gap"]
            else:
                for c, cx, cy in crows:
                    ops.append(("atom", x0 + cx, ytop + th + cgap + cy, c))
        y_logo_end = y + block
        y = max(y + block, ytop + group_h)
        if self.level == "mini":
            self._lay[key] = (ops, y)
            return self._lay[key]
        ya = y + gap_td
        if beside:
            yd = ytop + group_h + gap_td
            for i, ln in enumerate(beside):
                ops.append(("text", x0, yd + i * st_d.lh + base(st_d), ln, st_d, None))
            ya = max(y_logo_end, yd + len(beside) * st_d.lh)
            if around:
                ya = yd + len(beside) * st_d.lh
                for i, ln in enumerate(around):
                    ops.append(("text", 0.0, ya + i * st_d.lh + base(st_d), ln, st_d, None))
                ya += len(around) * st_d.lh
        elif desc:
            if self.desc_cols > 1 and wa >= mm(90):
                gcol = mm(4.5)
                wc = (wa - gcol * (self.desc_cols - 1)) / self.desc_cols
                dl = wrap(desc, st_d, wc)
                per = math.ceil(len(dl) / self.desc_cols)
                for i, ln in enumerate(dl):
                    c, r_ = divmod(i, per)
                    ops.append(("text", c * (wc + gcol), ya + r_ * st_d.lh + base(st_d), ln, st_d, None))
                ya += per * st_d.lh
            else:
                dl = wrap(desc, st_d, wa)
                for i, ln in enumerate(dl):
                    ops.append(("text", 0.0, ya + i * st_d.lh + base(st_d), ln, st_d, None))
                ya += len(dl) * st_d.lh
        else:
            ya = y
        # the rest goes below the description, or in zone B
        if zb:
            xb, wb, yb = zb[0], zb[1], y_id + (K["flag"] * 0.85 if flagged else mm(0.4))
        else:
            xb, wb, yb = 0.0, W, ya
        first = True
        if n["res"]:
            sn = ST["note"]
            if not zb:
                yb += mm(1.3) * SCALE
            pw = tw("WATCH", ST["chip"]) - ST["chip"].ls + 2 * K["chip_px"]
            ops.append(("watch", xb, yb + (sn.lh - K["chip_h"]) / 2, pw))
            nl = wrap(tidy(n["res"]), sn, wb, first_indent=pw + mm(1.4))
            for i, ln in enumerate(nl):
                ops.append(("text", xb + (pw + mm(1.4) if i == 0 else 0.0), yb + i * sn.lh + base(sn), ln, sn, None))
            yb += len(nl) * sn.lh
            first = False
        pills = [Pill(self.nid, b, t, suffix=TAG_SUFFIX.get((self.nid, b), "")) for b, t in TAGS.get(self.nid, [])]
        for prefix, target, edges in GROUP_TAGS.get(self.nid, []):
            pills.append(Pill(self.nid, target, False, prefix=prefix, edges=edges))
        if pills:
            if not (zb and first):
                yb += mm(1.25) * SCALE
            rows, ph = flow(pills, wb, K["pill_gap"], K["pill_row"])
            for a, ax, ay in rows:
                ops.append(("atom", xb + ax, yb + ay, a))
            yb += ph - (K["pill_row"] - K["pill_h"])
            first = False
        lf = LINKED_FROM.get(self.nid, [])
        if self.nid in LINKED_FROM_SHOW and lf:
            atoms = [Word("Linked from", "lf_b", gap_after=mm(1.4))]
            by_reg = collections.defaultdict(list)
            for a, tbc in lf:
                by_reg[region_of(a)].append(label_of(a) + (" (to confirm)" if tbc else ""))
            for reg in sorted(by_reg):
                atoms.append(Badge(reg))
                names = by_reg[reg]
                for i, nm in enumerate(names):
                    last = i == len(names) - 1
                    words = (nm + ("" if last else ",")).split(" ")
                    for j, wd in enumerate(words):
                        endw = j == len(words) - 1
                        atoms.append(Word(wd, "lf", gap_after=(mm(1.9) if last else mm(1.0)) if endw else mm(0.75)))
            if not (zb and first):
                yb += mm(1.1) * SCALE
            rows, lh_ = flow(atoms, wb, mm(1.0), K["pill_h"] * 0.93)
            for a, ax, ay in rows:
                ops.append(("atom", xb + ax, yb + ay, a))
            yb += lh_
            first = False
        if self.extra is not None:
            if not (zb and first):
                yb += mm(1.6)
            eh = self.extra.nat(wb)
            ops.append(("item", xb, yb, self.extra, wb, eh))
            yb += eh
        # nothing may be wider than the column it was laid out in
        for op in ops:
            if op[0] == "text":
                right = op[1] + tw(op[3], op[4])
                limit = W if (zb is None or op[1] >= zb[0] - 0.01) else wa
                if right > limit + 0.6:
                    OVERFLOW.append((self.nid, op[3][:50], right - limit))
            elif op[0] == "atom":
                if op[1] + op[3].w > W + 0.6:
                    OVERFLOW.append((self.nid, type(op[3]).__name__, op[1] + op[3].w - W))
        self._lay[key] = (ops, max(ya, yb))
        return self._lay[key]

    def nat(self, W):
        return self.lay(W)[1]

    def draw(self, x, y, W):
        ops, _ = self.lay(W)
        for op in ops:
            kind = op[0]
            if kind == "text":
                CV.text(x + op[1], y + op[2], op[3], op[4], fill=op[5])
            elif kind == "atom":
                op[3].draw(x + op[1], y + op[2])
            elif kind == "logo":
                CV.add(LOGOS.use(LOGO[self.nid][0], x + op[1], y + op[2], op[3]))
            elif kind == "eyenum":
                badge(x + op[1], y + op[2], op[3], d=K["eye_d"], st="eyenum")
            elif kind == "watch":
                st = ST["chip"]
                CV.add(f'<rect x="{n2(x + op[1])}" y="{n2(y + op[2])}" width="{n2(op[3])}" height="{n2(K["chip_h"])}" '
                       f'rx="{n2(K["chip_r"])}" fill="{WATCH}"/>')
                CV.text(x + op[1] + K["chip_px"], y + op[2] + (K["chip_h"] + CAP * st.size) / 2, "WATCH", st)
            elif kind == "item":
                op[3].place(x + op[1], y + op[2], op[4], op[5])
                op[3].draw()


def flag_corner(x1, y0, r) -> str:
    """Black corner flag (top right) on a box that is flagged to watch."""
    f = K["flag"]
    return (f'<path d="M{n2(x1 - f)} {n2(y0)}H{n2(x1 - r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x1)} {n2(y0 + r)}V{n2(y0 + f)}Z" '
            f'fill="{WATCH}"/>')


def node_open(nid, extra_cls="") -> str:
    n = NODE[nid]
    cls = "node" + (" " + extra_cls if extra_cls else "")
    tags = " ".join(n["lic"])
    return (f'<g id="n-{slug(nid)}" class="{cls}" data-node="{esc(nid)}" data-region="{region_of(nid)}" '
            f'data-tags="{tags}">')


class Card(Item):
    """A node without a tray."""

    def __init__(self, nid, level="leaf", grow=1.0, **kw):
        super().__init__()
        self.nid = nid
        self.head = Head(nid, level=level, **kw)
        self.grow = grow
        self.level = level
        self.name = nid

    def direct_nodes(self):
        return [self.nid]

    def insets(self):
        px = K["padx"]
        py = K["pady"] * (0.62 if self.level == "mini" else 1.0)
        return K["band"] + px, px, py

    def natural(self, w):
        l, r, py = self.insets()
        return self.head.nat(w - l - r) + 2 * py

    def draw(self):
        n = NODE[self.nid]
        tint, edge = tint_of(n)
        r = K["r_card"]
        x, y, w, h = self.x, self.y, self.w, self.h
        CV.placed[self.nid] += 1
        CV.geo[self.nid] = {"frame": (x, y, w, h), "head": (x, y, w, h)}
        CV.box("card", self.nid, x, y, w, h)
        CV.owner.append(self.nid)
        CV.add(node_open(self.nid))
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="{tint}"/>')
        CV.add(stripes(x, y, h, colour_keys(n), r, r))
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="none" '
               f'stroke="{edge}" stroke-width="{K["stroke_card"]}"/>')
        if n["res"]:
            CV.add(flag_corner(x + w, y, r))
        l, rr_, py = self.insets()
        self.head.draw(x + l, y + py, w - l - rr_)
        CV.add("</g>")
        CV.owner.pop()


class Hub(Item):
    """A node with a tray: its own header zone plus the boxes that are linked to it.

    head="left"    header zone down the left side, tray to the right
    head="top"     header zone across the top, tray below
    head="corner"  header zone top left, optional `under` boxes below it inside the tray, tray to the right
    head="notch"   header zone top left, tray to the right at full height; `outside` boxes sit below the
                   header, outside the frame (they are not linked to this hub)
    """

    def __init__(self, nid, body, head="top", head_w=None, level="sub", under=None, outside=None, name="",
                 ngap=3.4, **kw):
        super().__init__()
        self.nid, self.body, self.mode, self.level, self.under, self.outside = nid, body, head, level, under, outside
        self.depth = 1
        self.head_w = mm(head_w) if head_w else None
        self.head = Head(nid, level=level, **kw)
        self.name = name or nid
        self.pad = K["pad_main"] if level == "main" else K["pad_sub"]
        self.rad = K["r_main"] if level == "main" else K["r_sub"]
        self.ngap = mm(ngap)         # notch: space between the outside boxes and the tray

    def kids(self):
        return [k for k in (self.body, self.under, self.outside) if k is not None]

    def direct_nodes(self):
        return [self.nid] + (self.outside.direct_nodes() if self.outside else [])

    def children(self):
        out = []
        for k in (self.body, self.under):
            if k is not None:
                out.extend(k.direct_nodes())
        return out

    def _hin(self):
        px = K["padx"] * (1.25 if self.level == "main" else 1.05)
        py = K["pady"] * (1.4 if self.level == "main" else 1.12)
        return K["band"] + px, px, py

    def head_h(self, hw):
        l, r, py = self._hin()
        return self.head.nat(hw - l - r) + 2 * py

    def natural(self, w):
        p = self.pad
        if self.mode == "left":
            return max(self.head_h(self.head_w), self.body.nat(w - self.head_w - 2 * p) + 2 * p)
        if self.mode == "top":
            return self.head_h(w) + self.body.nat(w - 2 * p) + 2 * p
        hh = self.head_h(self.head_w)
        tray = self.body.nat(w - self.head_w - 2 * p) + 2 * p
        if self.mode == "notch":
            return max(hh + (K["gap"] + self.outside.nat(self.head_w - self.ngap) if self.outside else 0.0), tray)
        return max(hh + (p + self.under.nat(self.head_w - p) + p if self.under else 0.0), tray)

    def arrange(self):
        p = self.pad
        x, y, w, h = self.x, self.y, self.w, self.h
        self.tray = (x, y, w, h)
        if self.mode == "left":
            self.hz = (x, y, self.head_w, h)
            self.body.place(x + self.head_w + p, y + p, w - self.head_w - 2 * p, h - 2 * p)
        elif self.mode == "top":
            hh = self.head_h(w)
            self.hz = (x, y, w, hh)
            self.body.place(x + p, y + hh + p, w - 2 * p, h - hh - 2 * p)
        else:
            hh = self.head_h(self.head_w)
            self.hz = (x, y, self.head_w, hh)
            if self.mode == "notch":
                self.tray = (x + self.head_w, y, w - self.head_w, h)
                if self.outside:
                    self.outside.place(x, y + hh + K["gap"], self.head_w - self.ngap, h - hh - K["gap"])
            elif self.under:
                self.under.place(x + p, y + hh + p, self.head_w - p, h - hh - 2 * p)
            self.body.place(x + self.head_w + p, y + p, w - self.head_w - 2 * p, h - 2 * p)

    def _notch_path(self):
        x, y, w, h = self.x, self.y, self.w, self.h
        hx, hy, hw, hh = self.hz
        r = self.rad
        r2 = mm(1.2)
        return (f"M{n2(x + r)} {n2(y)}H{n2(x + w - r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x + w)} {n2(y + r)}"
                f"V{n2(y + h - r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x + w - r)} {n2(y + h)}"
                f"H{n2(x + hw + r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x + hw)} {n2(y + h - r)}"
                f"V{n2(y + hh + r2)}A{n2(r2)} {n2(r2)} 0 0 0 {n2(x + hw - r2)} {n2(y + hh)}"
                f"H{n2(x + r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x)} {n2(y + hh - r)}"
                f"V{n2(y + r)}A{n2(r)} {n2(r)} 0 0 1 {n2(x + r)} {n2(y)}Z")

    def draw(self):
        n = NODE[self.nid]
        tint, edge = tint_of(n, head=True)
        keys = colour_keys(n)
        x, y, w, h = self.x, self.y, self.w, self.h
        r = self.rad
        sw = K["stroke"]
        hx, hy, hw, hh = self.hz
        fill = TRAY[self.depth % 2]
        CV.placed[self.nid] += 1
        CV.geo[self.nid] = {"frame": self.tray, "head": self.hz}
        CV.box("hub", self.nid, *self.tray)
        CV.box("head", self.nid, hx, hy, hw, hh, parent=self.nid)
        CV.owner.append(self.nid)
        CV.add(node_open(self.nid, "hub"))
        if self.mode == "notch":
            outline = f'<path d="{self._notch_path()}" fill="none" stroke="{RULE}" stroke-width="{sw}"/>'
            CV.add(f'<path d="{self._notch_path()}" fill="{fill}"/>')
            CV.add(f'<path d="{rr(hx, hy, hw, hh, tl=r, bl=r)}" fill="{tint}"/>')
            CV.add(stripes(hx, hy, hh, keys, r, r))
            CV.add(f'<path d="M{n2(hx + hw)} {n2(y)}V{n2(hy + hh)}" stroke="{RULE}" stroke-width="{sw}"/>')
        else:
            outline = (f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="none" '
                       f'stroke="{RULE}" stroke-width="{sw}"/>')
            CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="{fill}"/>')
            if self.mode == "left":
                CV.add(f'<path d="{rr(hx, hy, hw, hh, tl=r, bl=r)}" fill="{tint}"/>')
                CV.add(stripes(hx, hy, hh, keys, r, r))
                CV.add(f'<path d="M{n2(hx + hw)} {n2(y)}V{n2(y + h)}" stroke="{RULE}" stroke-width="{sw}"/>')
            elif self.mode == "top":
                CV.add(f'<path d="{rr(hx, hy, hw, hh, tl=r, tr=r)}" fill="{tint}"/>')
                CV.add(stripes(hx, hy, hh, keys, r, 0))
                CV.add(f'<path d="M{n2(x)} {n2(hy + hh)}H{n2(x + w)}" stroke="{RULE}" stroke-width="{sw}"/>')
            else:
                CV.add(f'<path d="{rr(hx, hy, hw, hh, tl=r)}" fill="{tint}"/>')
                CV.add(stripes(hx, hy, hh, keys, r, 0))
                CV.add(f'<path d="M{n2(hx + hw)} {n2(y)}V{n2(hy + hh)}H{n2(x)}" stroke="{RULE}" stroke-width="{sw}" fill="none"/>')
        CV.add(outline)
        if n["res"]:
            CV.add(flag_corner(hx + hw, hy, r if self.mode == "top" else 0))
        l, rr_, py = self._hin()
        self.head.draw(hx + l, hy + py, hw - l - rr_)
        for k in (self.body, self.under):
            if k is not None:
                k.draw()
        CV.add("</g>")
        CV.owner.pop()
        if self.outside is not None:
            CV.owner.append(None)
            self.outside.draw()
            CV.owner.pop()


class Note(Item):
    """A short reference note that is not a node: a title and paragraphs with a bold lead-in."""
    grow = 0.0

    def __init__(self, nid, title, paras, source=""):
        super().__init__()
        self.nid, self.title, self.paras, self.source = nid, title, paras, source
        self.name = nid

    def _lay(self, w):
        px = mm(2.4)
        sb, sn, st = ST["note_b"], ST["note"], ST["t_node"]
        out = [("t", l) for l in wrap(self.title, st, w - 2 * px)]
        for lead, text in self.paras:
            ind = tw(lead, sb) + mm(1.2)
            lines = wrap(text, sn, w - 2 * px, first_indent=ind)
            out.append(("lead", lead, ind, lines[0]))
            out.extend(("p", l) for l in lines[1:])
        if self.source:
            out.extend(("s", l) for l in wrap(self.source, ST["lf"], w - 2 * px))
        return px, out

    def natural(self, w):
        px, rows = self._lay(w)
        h = mm(1.9) * 2
        for r in rows:
            h += ST["t_node"].lh + mm(0.5) if r[0] == "t" else (ST["lf"].size * 1.35 if r[0] == "s" else ST["note"].lh)
        return h + mm(1.0) * sum(1 for r in rows if r[0] == "lead")

    def draw(self):
        px, rows = self._lay(self.w)
        sb, sn, st, sl = ST["note_b"], ST["note"], ST["t_node"], ST["lf"]
        x, y, w, h = self.x, self.y, self.w, self.h
        CV.box("free", self.nid, x, y, w, h)
        CV.add(f'<g id="{self.nid}" class="reference">')
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(K["r_card"])}" fill="#FFFFFF" '
               f'stroke="{RULE}" stroke-width="{K["stroke_card"]}" stroke-dasharray="none"/>')
        yy = y + mm(1.9)
        for r in rows:
            if r[0] == "t":
                CV.text(x + px, yy + base(st), r[1], st)
                yy += st.lh + mm(0.5)
            elif r[0] == "lead":
                yy += mm(1.0)
                CV.text(x + px, yy + base(sn), r[1], sb)
                CV.text(x + px + r[2], yy + base(sn), r[3], sn)
                yy += sn.lh
            elif r[0] == "p":
                CV.text(x + px, yy + base(sn), r[1], sn)
                yy += sn.lh
            else:
                CV.text(x + px, yy + sl.size * 1.05, r[1], sl)
                yy += sl.size * 1.35
        CV.add("</g>")


def capability_note():
    """The brain's second harness table (Standard against Microsoft Copilot), folded into three lists."""
    head = CAPABILITY_TABLE[0]
    i_std, i_mc = head.index("Standard"), head.index("Microsoft Copilot")
    keep = {"Dataverse", "Azure", "MCP", "Work", "Web"}

    def nice(s):
        return s if s.split()[0] in keep else s[0].lower() + s[1:]

    both = [nice(r[0]) for r in CAPABILITY_TABLE[1:] if r[i_std] == "Yes" and r[i_mc] == "Yes"]
    std = [nice(r[0]) for r in CAPABILITY_TABLE[1:] if r[i_std] == "Yes" and r[i_mc] == "No"]
    mc = [nice(r[0]) for r in CAPABILITY_TABLE[1:] if r[i_std] == "No" and r[i_mc] == "Yes"]
    unk = [r[0] for r in CAPABILITY_TABLE[1:] if "?" in (r[i_std], r[i_mc])]
    paras = []
    if both:
        paras.append(("Both:", ", ".join(both) + "."))
    if std:
        paras.append(("Standard only:", ", ".join(std) + "."))
    if mc:
        paras.append(("Microsoft Copilot only:", ", ".join(mc) + "."))
    if unk:
        paras.append(("To confirm:", ", ".join(unk) + "."))
    return Note("capability-detail", "Standard and Microsoft Copilot harnesses: capability detail", paras)


class Region(Item):
    """Cluster frame."""

    def __init__(self, key, body):
        super().__init__()
        self.key, self.body = key, body
        self.num = REGION_NUM[key]
        self.name = f"region {self.num}"

    def kids(self):
        return [self.body]

    def natural(self, w):
        return self.body.nat(w - 2 * K["pad_region"]) + 2 * K["pad_region"]

    def arrange(self):
        p = K["pad_region"]
        self.body.place(self.x + p, self.y + p, self.w - 2 * p, self.h - 2 * p)

    def draw(self):
        CV.box("region", self.key, self.x, self.y, self.w, self.h)
        CV.add(f'<g id="region-{self.num}" class="region" data-cluster="{self.key}">')
        CV.add(f'<rect x="{n2(self.x)}" y="{n2(self.y)}" width="{n2(self.w)}" height="{n2(self.h)}" '
               f'rx="{n2(K["r_region"])}" fill="{REGION_BG}"/>')
        self.body.draw()
        CV.add("</g>")


def eyebrow(key):
    return (REGION_NUM[key], REGION_LABEL[key])


def hub_nest(self):
    return {frozenset((self.nid, c)) for c in self.children()}


Hub.nest_pairs = hub_nest


# ═════════════════════════════════════════════════════════════════════════════
#  9. SPECIAL BLOCKS
# ═════════════════════════════════════════════════════════════════════════════
def tick(x, y, s, yes: bool) -> str:
    """Tick or cross, s wide, centred on (x + s/2, y)."""
    if yes:
        return (f'<path d="M{n2(x)} {n2(y)}l{n2(s * 0.34)} {n2(s * 0.36)}l{n2(s * 0.62)} {n2(-s * 0.74)}" fill="none" '
                f'stroke="{INK}" stroke-width="{n2(s * 0.19)}" stroke-linecap="round" stroke-linejoin="round"/>')
    a = s * 0.36
    cx = x + s / 2
    return (f'<path d="M{n2(cx - a)} {n2(y - a)}L{n2(cx + a)} {n2(y + a)}M{n2(cx + a)} {n2(y - a)}L{n2(cx - a)} {n2(y + a)}" '
            f'fill="none" stroke="#8793A3" stroke-width="{n2(s * 0.17)}" stroke-linecap="round"/>')


class HarnessGrid(Item):
    """Harness Types as the corner of a comparison grid: its three harnesses head the columns and the rows
    are the comparison table from the brain."""

    def __init__(self, label_w=42.0):
        super().__init__()
        self.nid = "Harness Types"
        self.name = self.nid
        self.cols = ["Standard Harness", "Microsoft Copilot Harness", "Customer Conversation Harness"]
        self.hub = Head(self.nid, level="sub")
        self.cards = [Card(c) for c in self.cols]
        head = HARNESS_TABLE[0]
        idx = [head.index(c.replace(" Harness", "")) for c in self.cols]
        self.rows = [(r[0], [r[i] for i in idx]) for r in HARNESS_TABLE[1:]]
        self.lw = mm(label_w)
        self.depth = 1

    def kids(self):
        return self.cards

    def direct_nodes(self):
        return [self.nid]

    def nest_pairs(self):
        return {frozenset((self.nid, c)) for c in self.cols}

    def _hin(self):
        px = K["padx"] * 1.05
        return K["band"] + px, px, K["pady"] * 1.1

    def _cw(self, w):
        return (w - self.lw - 2 * K["pad_sub"] - 2 * K["gap"]) / 3

    def _top(self, w):
        p = K["pad_sub"]
        l, r, py = self._hin()
        hh = self.hub.nat(self.lw - l - r) + 2 * py
        ch = max(c.nat(self._cw(w)) for c in self.cards)
        return max(hh, p + ch + p * 0.7)

    def _table(self, w):
        st, sb = ST["td"], ST["td_b"]
        cw = self._cw(w)
        l, r, _ = self._hin()
        icon = st.size * 1.05
        out = []
        for lab, cells in self.rows:
            ll = wrap(lab, sb, self.lw - l - mm(1.2))
            cl = []
            for c in cells:
                yn = c in ("Yes", "No")
                cl.append((yn, wrap(c, st, cw - K["band"] - 2 * K["padx"] - (icon + mm(1.0) if yn else 0.0))))
            nl = max([len(ll)] + [len(c[1]) for c in cl])
            out.append((ll, cl, nl * st.lh + mm(1.7) * SCALE))
        return out

    def natural(self, w):
        return self._top(w) + sum(r[2] for r in self._table(w)) + mm(1.0)

    def arrange(self):
        p, g = K["pad_sub"], K["gap"]
        cw = self._cw(self.w)
        spare = self.h - self.natural(self.w)
        self.top = self._top(self.w) + max(0.0, spare)
        x = self.x + self.lw + p
        for c in self.cards:
            c.place(x, self.y + p, cw, self.top - p - p * 0.7)
            x += cw + g

    def draw(self):
        n = NODE[self.nid]
        tint, _ = tint_of(n, head=True)
        keys = colour_keys(n)
        x, y, w, h = self.x, self.y, self.w, self.h
        r = K["r_sub"]
        hz = (x, y, self.lw, self.top)
        CV.placed[self.nid] += 1
        CV.geo[self.nid] = {"frame": (x, y, w, h), "head": hz}
        CV.box("hub", self.nid, x, y, w, h)
        CV.box("head", self.nid, *hz, parent=self.nid)
        CV.owner.append(self.nid)
        CV.add(node_open(self.nid, "hub"))
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="{TRAY[self.depth % 2]}"/>')
        CV.add(f'<path d="{rr(x, y, self.lw, self.top, tl=r)}" fill="{tint}"/>')
        CV.add(stripes(x, y, self.top, keys, r, 0))
        l, rr_, py = self._hin()
        self.hub.draw(x + l, y + py, self.lw - l - rr_)
        for c in self.cards:
            c.draw()
        # the comparison rows
        st, sb = ST["td"], ST["td_b"]
        icon = st.size * 1.05
        yy = y + self.top
        CV.add(f'<g class="harness-table" id="harness-comparison">')
        for i, (ll, cl, rh) in enumerate(self._table(w)):
            CV.add(f'<path d="M{n2(x)} {n2(yy)}H{n2(x + w)}" stroke="{RULE if i == 0 else RULE_L}" stroke-width="{K["stroke"] if i == 0 else 1.6}"/>')
            ty = yy + mm(0.85) * SCALE
            for j, ln in enumerate(ll):
                CV.text(x + l, ty + j * st.lh + base(st), ln, sb)
            for card, (yn, lines) in zip(self.cards, cl):
                cx = card.x + K["band"] + K["padx"]
                if yn:
                    CV.add(tick(cx, ty + st.lh / 2, icon, lines[0] == "Yes"))
                    cx += icon + mm(1.0)
                for j, ln in enumerate(lines):
                    CV.text(cx, ty + j * st.lh + base(st), ln, sb if yn and ln == "Yes" else st)
            yy += rh
        CV.add("</g>")
        CV.add(f'<path d="M{n2(x + self.lw)} {n2(y)}V{n2(y + self.top)}" stroke="{RULE}" stroke-width="{K["stroke"]}"/>')
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(r)}" fill="none" '
               f'stroke="{RULE}" stroke-width="{K["stroke"]}"/>')
        CV.add("</g>")
        CV.owner.pop()


class CreditFigure(Item):
    """One Copilot credit = US$0.01, the figure Alex wants on the page."""
    grow = 0.0

    def __init__(self):
        super().__init__()
        self.name = "credit figure"
        self.fig = "1 credit = US$0.01"
        self.sub = "One Copilot credit at the pay-as-you-go rate, per Microsoft\u2019s Copilot Credits Guide."

    def natural(self, w):
        sf, ss = ST["fig"], ST["fig_s"]
        return mm(2.2) + sf.size * 1.02 + mm(0.9) + len(wrap(self.sub, ss, w - mm(5.0))) * ss.lh + mm(2.0)

    def draw(self):
        sf, ss = ST["fig"], ST["fig_s"]
        x, y, w, h = self.x, self.y, self.w, self.h
        c = LIC["credits"]
        CV.box("free", "credit-figure", x, y, w, h)
        CV.add('<g id="credit-figure">')
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(K["r_card"])}" fill="{c["tint"]}" '
               f'stroke="{c["solid"]}" stroke-width="3"/>')
        by = y + mm(2.2) + CAP * sf.size + sf.size * 0.06
        CV.text(x + mm(2.6), by, self.fig, sf)
        yy = by + sf.size * 0.26 + mm(0.9)
        for i, ln in enumerate(wrap(self.sub, ss, w - mm(5.0))):
            CV.text(x + mm(2.6), yy + i * ss.lh + base(ss), ln, ss)
        CV.add("</g>")


def shield_icon(x, y, s) -> str:
    """Green shield with a tick, s high."""
    w = s * 0.84
    d = (f"M{n2(x + w / 2)} {n2(y)}L{n2(x + w)} {n2(y + s * 0.17)}V{n2(y + s * 0.5)}"
         f"C{n2(x + w)} {n2(y + s * 0.77)} {n2(x + w * 0.78)} {n2(y + s * 0.93)} {n2(x + w / 2)} {n2(y + s)}"
         f"C{n2(x + w * 0.22)} {n2(y + s * 0.93)} {n2(x)} {n2(y + s * 0.77)} {n2(x)} {n2(y + s * 0.5)}V{n2(y + s * 0.17)}Z")
    t = (f"M{n2(x + w * 0.27)} {n2(y + s * 0.52)}L{n2(x + w * 0.44)} {n2(y + s * 0.67)}L{n2(x + w * 0.74)} {n2(y + s * 0.35)}")
    return (f'<path d="{d}" fill="{SHIELD}"/><path d="{t}" fill="none" stroke="#FFFFFF" stroke-width="{n2(s * 0.085)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


class Shield(Item):
    """Enterprise Data Protection: stands on its own, no links. Its text grows to fill the box it is given
    (up to 1.5 times the map's sizes), because this is the statement Alex wants read first."""

    def __init__(self, cols=1, grow=1.0, max_scale=1.5):
        super().__init__()
        self.nid = "Enterprise Data Protection"
        self.name = self.nid
        self.cols = cols
        self.grow = grow
        self.max_scale = max_scale
        self.tag = "STANDS ALONE \u00b7 NO LINKS"

    def direct_nodes(self):
        return [self.nid]

    @staticmethod
    def _styles(f):
        bt, bd = ST["t_sub"], ST["desc"]
        st_t = Style("edp_t", bt.size * f, bt.weight, bt.fill, -0.004, bt.family, 1.2, False)
        st_d = Style("edp_d", bd.size * f, bd.weight, bd.fill, 0.0, bd.family, 1.3, False)
        return st_t, st_d

    def _lay(self, w, f=1.0):
        st_t, st_d = self._styles(f)
        sc = ST["chip"]
        px = mm(3.0)
        narrow = w < mm(130)
        icon = (mm(12.5) if narrow else mm(15.0)) * min(f, 1.3)
        xt = px + icon * 0.84 + mm(2.8)
        lw = tw(self.tag, sc) - sc.ls + 2 * K["chip_px"]
        desc = tidy(NODE[self.nid]["d"])
        if narrow:
            tl = wrap(label_of(self.nid), st_t, w - xt - px)
            head_h = max(icon, len(tl) * st_t.lh + mm(1.0) + K["chip_h"])
            dl = wrap(desc, st_d, w - 2 * px)
            total = head_h + mm(2.2) * f + len(dl) * st_d.lh
            return {"narrow": True, "px": px, "icon": icon, "xt": xt, "tl": tl, "head_h": head_h, "dl": dl,
                    "lw": lw, "total": total, "st": (st_t, st_d), "f": f}
        wt = w - xt - px
        gcol = mm(5.0)
        wc = (wt - gcol * (self.cols - 1)) / self.cols
        dl = wrap(desc, st_d, wc)
        per = math.ceil(len(dl) / self.cols)
        total = max(icon, st_t.lh + mm(1.0) * SCALE + per * st_d.lh)
        return {"narrow": False, "px": px, "icon": icon, "xt": xt, "dl": dl, "per": per, "wc": wc, "gcol": gcol,
                "lw": lw, "total": total, "st": (st_t, st_d), "f": f}

    def natural(self, w):
        return self._lay(w)["total"] + 2 * mm(2.8)

    def _fit(self):
        """Largest text scale whose layout still fits the height given."""
        best = self._lay(self.w, 1.0)
        f = 1.0
        while f + 0.02 <= self.max_scale:
            trial = self._lay(self.w, f + 0.02)
            if trial["total"] + 2 * mm(3.4) > self.h:
                break
            best, f = trial, f + 0.02
        return best

    def draw(self):
        x, y, w, h = self.x, self.y, self.w, self.h
        L_ = self._fit()
        st_t, st_d = L_["st"]
        ST["edp_t"], ST["edp_d"] = st_t, st_d
        sc = ST["chip"]
        px, icon, xt = L_["px"], L_["icon"], L_["xt"]
        CV.placed[self.nid] += 1
        CV.geo[self.nid] = {"frame": (x, y, w, h), "head": (x, y, w, h)}
        CV.box("card", self.nid, x, y, w, h)
        CV.owner.append(self.nid)
        CV.add(node_open(self.nid, "standalone"))
        CV.add(f'<rect x="{n2(x + 2)}" y="{n2(y + 2)}" width="{n2(w - 4)}" height="{n2(h - 4)}" rx="{n2(K["r_sub"])}" '
               f'fill="{SHIELD_TINT}" stroke="{SHIELD}" stroke-width="4"/>')
        y0 = y + (h - L_["total"]) / 2

        def chip(cx, cy):
            CV.add(f'<rect x="{n2(cx)}" y="{n2(cy)}" width="{n2(L_["lw"])}" height="{n2(K["chip_h"])}" rx="{n2(K["chip_r"])}" fill="{SHIELD}"/>')
            CV.text(cx + K["chip_px"], cy + (K["chip_h"] + CAP * sc.size) / 2, self.tag, sc)

        if L_["narrow"]:
            tl = L_["tl"]
            CV.add(shield_icon(x + px, y0 + (L_["head_h"] - icon) / 2, icon))
            ty = y0 + (L_["head_h"] - (len(tl) * st_t.lh + mm(1.0) + K["chip_h"])) / 2
            for i, ln in enumerate(tl):
                CV.text(x + xt, ty + i * st_t.lh + base(st_t), ln, st_t)
            chip(x + xt, ty + len(tl) * st_t.lh + mm(1.0))
            yy = y0 + L_["head_h"] + mm(2.2) * L_["f"]
            for i, ln in enumerate(L_["dl"]):
                CV.text(x + px, yy + i * st_d.lh + base(st_d), ln, st_d)
        else:
            text_h = st_t.lh + mm(1.0) * SCALE + L_["per"] * st_d.lh
            ty = y0 + (L_["total"] - text_h) / 2
            CV.add(shield_icon(x + px, y0 + (L_["total"] - icon) / 2, icon))
            tw_ = CV.text(x + xt, ty + base(st_t), label_of(self.nid), st_t)
            chip(x + xt + tw_ + mm(2.6), ty + (st_t.lh - K["chip_h"]) / 2)
            yy = ty + st_t.lh + mm(1.0) * SCALE
            for i, ln in enumerate(L_["dl"]):
                c, r_ = divmod(i, L_["per"])
                CV.text(x + xt + c * (L_["wc"] + L_["gcol"]), yy + r_ * st_d.lh + base(st_d), ln, st_d)
        CV.add("</g>")
        CV.owner.pop()


class VennBand(Item):
    """Regions 6 and 7 as two overlapping frames: the providers that are both in Copilot model choice and
    hosted in Foundry sit in the overlap, so one box shows both links."""

    def __init__(self, mc_under, shared, f_body, hw1=92.0, ws=150.0, hw2=92.0):
        super().__init__()
        self.name = "regions 6 and 7"
        self.mc, self.fy = "Model Choice", "Foundry Model Catalogue"
        self.h1 = Head(self.mc, level="main", eyebrow=eyebrow("models"))
        self.h2 = Head(self.fy, level="main", eyebrow=eyebrow("foundry"))
        self.under, self.shared, self.body = mc_under, shared, f_body
        self.hw1, self.ws, self.hw2 = mm(hw1), mm(ws), mm(hw2)

    def kids(self):
        return [self.under, self.shared, self.body]

    def direct_nodes(self):
        return []

    def nest_pairs(self):
        sh = self.shared.direct_nodes()
        out = {frozenset((self.mc, c)) for c in self.under.direct_nodes() + sh}
        out |= {frozenset((self.fy, c)) for c in sh + self.body.direct_nodes()}
        return out

    def _hin(self):
        px = K["padx"] * 1.25
        return K["band"] + px, px, K["pady"] * 1.35

    def _xs(self, w):
        p = K["pad_main"]
        pr = K["pad_region"]
        x0 = pr
        xs0 = x0 + self.hw1                # Foundry frame starts where the Model Choice header ends
        xs1 = xs0 + p + self.ws + p        # Model Choice frame ends after the shared zone
        xb = xs1 + self.hw2 + p
        return p, pr, x0, xs0, xs1, xb, w - pr - p - xb

    def _heights(self, w):
        p, pr, x0, xs0, xs1, xb, wb = self._xs(w)
        l, r, py = self._hin()
        hh1 = self.h1.nat(self.hw1 - l - r) + 2 * py
        hh2 = self.h2.nat(self.hw2 - l - r) + 2 * py
        left = hh1 + p + self.under.nat(self.hw1 - 2 * p) + p
        return hh1, hh2, max(left, self.shared.nat(self.ws) + 2 * p, hh2, self.body.nat(wb) + 2 * p)

    def natural(self, w):
        return self._heights(w)[2] + 2 * K["pad_region"]

    def arrange(self):
        p, pr, x0, xs0, xs1, xb, wb = self._xs(self.w)
        hh1, hh2, _ = self._heights(self.w)
        H = self.h - 2 * pr
        X, Y = self.x, self.y + pr
        self.f1 = (X + x0, Y, xs1 - x0, H)
        self.f2 = (X + xs0, Y, self.w - pr - xs0, H)
        self.z1 = (X + x0, Y, self.hw1, hh1)
        self.z2 = (X + xs1, Y, self.hw2, H)
        self.under.place(X + x0 + p, Y + hh1 + p, self.hw1 - 2 * p, H - hh1 - 2 * p)
        self.shared.place(X + xs0 + p, Y + p, self.ws, H - 2 * p)
        self.body.place(X + xb, Y + p, wb, H - 2 * p)

    def draw(self):
        r = K["r_main"]
        sw = K["stroke"]
        CV.box("region", "models+foundry", self.x, self.y, self.w, self.h)
        CV.add('<g id="region-6-7" class="region" data-cluster="models foundry">')
        CV.add(f'<rect x="{n2(self.x)}" y="{n2(self.y)}" width="{n2(self.w)}" height="{n2(self.h)}" rx="{n2(K["r_region"])}" fill="{REGION_BG}"/>')
        f1, f2 = self.f1, self.f2
        for f in (f2, f1):
            CV.add(f'<rect x="{n2(f[0])}" y="{n2(f[1])}" width="{n2(f[2])}" height="{n2(f[3])}" rx="{n2(r)}" fill="#FFFFFF"/>')
        ox0, ox1 = f2[0], f1[0] + f1[2]
        CV.add(f'<rect x="{n2(ox0)}" y="{n2(f1[1])}" width="{n2(ox1 - ox0)}" height="{n2(f1[3])}" fill="#F1EEFA"/>')
        for nid, head, zone, frame, mode in ((self.mc, self.h1, self.z1, f1, "corner"), (self.fy, self.h2, self.z2, f2, "mid")):
            n = NODE[nid]
            tint, _ = tint_of(n, head=True)
            keys = colour_keys(n)
            CV.placed[nid] += 1
            CV.geo[nid] = {"frame": frame, "head": zone}
            CV.box("hub", nid, *frame)
            CV.box("head", nid, *zone, parent=nid)
            CV.owner.append(nid)
            CV.add(node_open(nid, "hub venn"))
            zx, zy, zw, zh = zone
            if mode == "corner":
                CV.add(f'<path d="{rr(zx, zy, zw, zh, tl=r)}" fill="{tint}"/>')
                CV.add(stripes(zx, zy, zh, keys, r, 0))
                CV.add(f'<path d="M{n2(zx)} {n2(zy + zh)}H{n2(zx + zw)}" stroke="{RULE}" stroke-width="{sw}"/>')
            else:
                CV.add(f'<rect x="{n2(zx)}" y="{n2(zy)}" width="{n2(zw)}" height="{n2(zh)}" fill="{tint}"/>')
                CV.add(stripes(zx, zy, zh, keys, 0, 0))
                CV.add(f'<path d="M{n2(zx + zw)} {n2(zy)}V{n2(zy + zh)}" stroke="{RULE}" stroke-width="{sw}"/>')
            if n["res"]:
                CV.add(flag_corner(zx + zw, zy, 0))
            l, rr_, py = self._hin()
            head.draw(zx + l, zy + py, zw - l - rr_)
            CV.add("</g>")
            CV.owner.pop()
        for f, dash in ((f2, ""), (f1, "")):
            CV.add(f'<rect x="{n2(f[0])}" y="{n2(f[1])}" width="{n2(f[2])}" height="{n2(f[3])}" rx="{n2(r)}" fill="none" '
                   f'stroke="{RULE}" stroke-width="{sw}"{dash}/>')
        CV.owner.append(self.mc)
        self.under.draw()
        CV.owner.pop()
        CV.owner.append(None)
        self.shared.draw()
        CV.owner.pop()
        CV.owner.append(self.fy)
        self.body.draw()
        CV.owner.pop()
        CV.add("</g>")


def person_icon(cx, cy, s, colour="#FFFFFF") -> str:
    return (f'<circle cx="{n2(cx)}" cy="{n2(cy - s * 0.23)}" r="{n2(s * 0.2)}" fill="{colour}"/>'
            f'<path d="M{n2(cx - s * 0.36)} {n2(cy + s * 0.44)}c0 {n2(-s * 0.5)} {n2(s * 0.72)} {n2(-s * 0.5)} {n2(s * 0.72)} 0Z" fill="{colour}"/>')


class UserBar(Item):
    grow = 0.0

    def __init__(self):
        super().__init__()
        self.nid = "User"
        self.name = "User"

    def natural(self, w):
        return USER_H

    def draw(self):
        x, y, w, h = self.x, self.y, self.w, self.h
        n = NODE[self.nid]
        CV.placed[self.nid] += 1
        CV.geo[self.nid] = {"frame": (x, y, w, h), "head": (x, y, w, h)}
        CV.box("card", self.nid, x, y, w, h)
        CV.box("region", "core", x, y, w, h)
        CV.owner.append(self.nid)
        CV.add(f'<g id="region-1" class="region" data-cluster="core">')
        CV.add(node_open(self.nid, "hub"))
        CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(mm(3.2))}" fill="{NAVY}"/>')
        cy = y + h / 2
        d = mm(6.0)
        cx = x + mm(4.2) + d / 2
        CV.add(f'<circle cx="{n2(cx)}" cy="{n2(cy)}" r="{n2(d / 2)}" fill="#FFFFFF"/>')
        su = ST["user_n"]
        CV.text(cx, cy + CAP * su.size / 2, "1", su, anchor="middle", check=False)
        px = cx + d / 2 + mm(4.2)
        CV.add(person_icon(px + mm(2.6), cy, mm(7.6)))
        st, sd = ST["user_t"], ST["user_d"]
        tx = px + mm(7.6)
        tw_ = CV.text(tx, cy + CAP * st.size / 2, label_of(self.nid), st)
        CV.text(tx + tw_ + mm(5.0), cy + CAP * sd.size / 2, tidy(n["d"]), sd)
        CV.add("</g></g>")
        CV.owner.pop()


# ═════════════════════════════════════════════════════════════════════════════
#  10. THE POSTER'S TREES: which node sits where
# ═════════════════════════════════════════════════════════════════════════════
ARROWS.update({
    ("Cowork", "Workflows"): {"pa": "head"},
    ("Skills", "Plugins"): {},
    ("Agent Mode", "Word"): {"comb": True}, ("Agent Mode", "Excel"): {"comb": True}, ("Agent Mode", "PowerPoint"): {"comb": True},
    ("Dynamics 365", "Dataverse"): {},
    # the IQ family: one bracket in the gap beside the Data Sources tray
    ("Work IQ", "Microsoft IQ"): {"comb": True, "ya": -3.4, "below": "Data Sources"},
    ("Web IQ", "Microsoft IQ"): {"comb": True}, ("Fabric IQ", "Microsoft IQ"): {"comb": True},
    ("Foundry IQ", "Microsoft IQ"): {"comb": True},
    ("Purview", "Agent 365"): {"pa": "head", "pb": "head"},
    ("Copilot+ PC", "Windows 11"): {},
    ("GitHub HydraFusion", "Local Models"): {},
})


def C(nid, **kw):
    return Card(nid, **kw)


def M(nid):
    return Card(nid, level="mini")


# Widths (mm) of the header zones and fixed columns. They were tuned so that the regions pack tightly;
# change one and the page re-fits itself (the type scale follows).
TUNE = {
    "app_hw": 70, "m365_hw": 76, "m365_side": 91, "teams_hw": 62, "onenote_w": 58, "wep_w": 59,
    "studio_hw": 95, "pub_hw": 38, "tools_w": 63, "harness_lw": 48, "as_split": 150,
    "ds_hw": 131, "wiq_hw": 123, "mcp_hw": 84, "agents_hw": 74,
    "venn_hw1": 92, "venn_ws": 150, "venn_hw2": 92, "prov_w": 64,
    "ccs_hw": 68, "credits_hw": 112, "r9_w": 141,
}


def build_regions():
    g = K["gap"]
    ga = mm(6.0)            # a gap wide enough to carry an arrow
    t = TUNE

    # 2 · Copilot app
    cowork = Hub("Cowork", C("Skills"), head="top")
    sp = lambda: Blank(Cap("x").natural(0), grow=0.0)      # keeps the column tops level with the captions
    cols = R([
        V([Cap("Surfaces"), C("Windows"), C("Browser"), C("Mobile"), Cap("Features"), C("Home")], gap=[mm(1.2), g, g, g, mm(1.2)]),
        V([Cap("Features"), C("Today"), C("Memory")], gap=[mm(1.2), g]),
        V([sp(), C("Workflows"), C("Workspaces")], gap=[mm(1.2), g]),
        V([sp(), cowork], gap=mm(1.2)),
        V([sp(), C("Chat"), C("Plugins")], gap=[mm(1.2), g]),
        V([sp(), C("Code"), C("Autopilots")], gap=[mm(1.2), g]),
    ], widths=[0.9, 1, 1, 1.5, 0.9, 2.0], gap=[g, g, ga, ga, g], balance=True, minw=47)
    app = Hub("Copilot App", cols, head="left", head_w=t["app_hw"], level="main", eyebrow=eyebrow("app"))
    r2 = Region("app", app)

    # 3 · Copilot in Microsoft 365 apps
    teams = Hub("Teams", R([V([C("Transcription"), C("Recap")]),
                            V([C("Interpreter"), C("Facilitator")]),
                            V([C("Channel Agent"), C("Agents in Chat and Group Chat")])], balance=True, minw=50),
                head="left", head_w=t["teams_hw"])
    m365 = Hub("Copilot in M365 Apps",
               R([teams, V([C("OneNote"), C("Whiteboard")]), V([C("Word"), C("Excel"), C("PowerPoint")])],
                 widths=[1, t["onenote_w"], t["wep_w"]]),
               head="left", head_w=t["m365_hw"], level="main", eyebrow=eyebrow("m365"))
    r3 = Region("m365", R([m365, V([C("Agent Mode"), C("Copilot Chat")])], widths=[1, t["m365_side"]], gap=mm(7.5)))

    # 4 · Copilot Studio and Power Platform
    internal = Hub("Internal Channels", C("M365 Copilot (channel)"), head="top")
    external = Hub("External Channels", R([C("Websites"), C("Custom Apps"), C("Messaging Channels")]), head="top")
    publishing = Hub("Publishing", R([internal, external], widths=[1, 2.4]), head="left", head_w=t["pub_hw"])
    agents_s = Hub("Agents (Studio)",
                   V([HarnessGrid(label_w=t["harness_lw"]), R([C("Tools"), publishing], widths=[t["tools_w"], 1])]),
                   head="top", split=t["as_split"])
    pp = Hub("Power Platform", V([C("Power Apps"), C("Power Automate"), C("Environments"),
                                  C("Power Platform Connectors"), C("Copilot Managed Runtime"), C("Dataverse")]),
             head="top")
    studio = Hub("Copilot Studio", R([pp, agents_s], widths=[1, 3.6], balance=True, minw=88), head="notch",
                 head_w=t["studio_hw"], level="main", eyebrow=eyebrow("studio"),
                 outside=V([capability_note(), Blank(), C("Dynamics 365", grow=0.0)]))
    r4 = Region("studio", studio)

    # 5 · Data sources and Microsoft IQ
    workiq = Hub("Work IQ", grid([C("Outlook"), C("SharePoint"), C("OneDrive"),
                                  C("Work IQ Extensibility"), C("Work IQ API"), C("Work IQ MCP")], 3),
                 head="left", head_w=t["wiq_hw"])
    mcp = Hub("MCP Servers", grid([C("External Solutions"), C("Third-party MCP Servers"),
                                   C("Microsoft MCP Servers"), C("Custom MCP Servers")], 2),
              head="left", head_w=t["mcp_hw"])
    row_b = R([V([C("Web IQ"), C("Fabric IQ"), C("Foundry IQ")]), mcp, V([C("Copilot Connectors"), C("APIs")])],
              widths=[1.1, 2.9, 1], balance=True, minw=58)
    agents = Hub("Agents", V([C("Agent Builder", grow=0.0), Blank()]), head="left", head_w=t["agents_hw"])
    ds = Hub("Data Sources", V([workiq, row_b]), head="notch", head_w=t["ds_hw"], level="main",
             eyebrow=eyebrow("data"), outside=V([agents, C("Microsoft IQ", grow=0.0)]), ngap=7.0)
    r5 = Region("data", ds)

    # 6 and 7 · Model choice and Foundry
    shared = V([Cap("In both: Copilot model choice and hosted in Foundry"),
                R([C("Anthropic Models", chips_below=True), C("OpenAI Models", chips_below=True)]),
                R([C("xAI Grok", chips_below=True), C("Mistral AI Models", chips_below=True)])])
    providers = V([Cap("Hosted in Foundry")] + [M(x) for x in (
        "Microsoft Models", "Meta Models", "Hugging Face Models", "Cohere Models", "NVIDIA Models",
        "Stability AI Models", "Black Forest Labs Models")] + [Blank()], gap=mm(1.4))
    f_body = R([V([C("DeepSeek"), C("Reasoning Models")]), providers, V([C("Guardrails"), C("Sovereignty")])],
               widths=[1, t["prov_w"], 1.15])
    band = VennBand(V([C("Auto"), Blank()]), shared, f_body, hw1=t["venn_hw1"], ws=t["venn_ws"], hw2=t["venn_hw2"])

    # 8 · Admin and security
    credits = Hub("Copilot Credits",
                  V([CreditFigure(), Cap("Consumption is driven by four things"),
                     R([C("Credits: Models"), C("Credits: Context"), C("Credits: Tools"), C("Credits: Runtime")],
                       widths=[1, 0.9, 1.05, 1.25])],
                    gap=[g, mm(1.2)]),
                  head="left", head_w=t["credits_hw"])
    ms = Hub("Microsoft Agents", V([R([C("Copilot for Sales"), C("Copilot for Service"), C("Copilot for Finance")]),
                                    C("Copilot for Legal")]), head="top")
    a365 = Hub("Agent 365", V([ms, C("Third-party Agents", grow=0.0)]), head="top")
    purview = Hub("Purview", R([C("DLP"), C("Sensitivity Labels")]), head="top")
    usage = Hub("Usage Analysis", C("Viva Insights"), head="top")
    tray8 = V([credits,
               R([V([a365, C("SharePoint Advanced Management", grow=0.0)]),
                  V([purview, C("Entra"), C("Defender"), usage])], widths=[1.9, 1], gap=ga, balance=True, minw=90)])
    ccs = Hub("Copilot Control System", tray8, head="notch", head_w=t["ccs_hw"], level="main",
              eyebrow=eyebrow("admin"), outside=V([Shield(), C("Intune", grow=0.0)]))
    r8 = Region("admin", ccs)

    # 9 · Hybrid intelligence
    mxc = Hub("MXC", R([C("Local Agents"), C("Local Apps")]), head="top")
    win = Hub("Windows 11", mxc, head="top")
    tray9 = V([C("Copilot+ PC"), win, R([C("GitHub HydraFusion"), C("Local Models")], gap=ga)], gap=[ga, g])
    hyb = Hub("Hybrid Intelligence", tray9, head="top", level="main", eyebrow=eyebrow("hybrid"))
    r9 = Region("hybrid", hyb)

    return {"r2": r2, "r3": r3, "r4": r4, "r5": r5, "band": band,
            "r89": R([r8, r9], widths=[1, t["r9_w"]], gap=RGAP)}


def set_depths(item, depth=0):
    """Alternate tray fills by nesting depth."""
    if isinstance(item, (Hub, HarnessGrid)):
        item.depth = depth
        depth += 1
    for k in item.kids():
        set_depths(k, depth)


# ═════════════════════════════════════════════════════════════════════════════
#  11. PAGE: header, legend, user bar, regions, footer
# ═════════════════════════════════════════════════════════════════════════════
ML = MR = mm(13.0)
MT = mm(10.0)
MB = mm(9.0)
RAIL = mm(11.5)             # column left of regions 2 to 5 that carries the User rail
RGAP = mm(4.0)              # gap between regions
X0, X1 = ML, PW - MR
XR = X0 + RAIL
USER_H = mm(10.6)
LEG_H = mm(35.0)
FOOT_H = mm(14.6)


def header_height() -> float:
    st = ST["title"]
    return CAP * st.size + DESC_ * st.size * 0.9


def draw_header(y0: float) -> float:
    """Title, subtitle, counts and the version stamp. Returns the bottom of the block."""
    st, ss, sx = ST["title"], ST["subtitle"], ST["stats"]
    by = y0 + CAP * st.size
    CV.add('<g id="header">')
    wt = CV.text(X0 - st.size * 0.03, by, TITLE, st)
    # version stamp, top right
    sv, s1 = ST["stamp_v"], ST["stamp"]
    lines = [f"Edition: {EDITION}", f"Built with {BUILT_WITH}"]
    pad = mm(3.6)
    w = max(tw(f"Version {VERSION}", sv), max(tw(l, s1) for l in lines)) + 2 * pad
    h1 = sv.size + mm(4.4)
    h2 = 2 * s1.lh + mm(3.6)
    x, y = X1 - w, y0
    r = mm(2.4)
    CV.add('<g id="version-stamp">')
    CV.add(f'<path d="{rr(x, y, w, h1, tl=r, tr=r)}" fill="{NAVY}"/>')
    CV.add(f'<path d="{rr(x, y + h1, w, h2, bl=r, br=r)}" fill="#FFFFFF"/>')
    CV.add(f'<rect x="{n2(x)}" y="{n2(y)}" width="{n2(w)}" height="{n2(h1 + h2)}" rx="{n2(r)}" fill="none" stroke="{NAVY}" stroke-width="5"/>')
    CV.text(x + pad, y + (h1 + CAP * sv.size) / 2, f"Version {VERSION}", sv, fill="#FFFFFF")
    for i, l in enumerate(lines):
        CV.text(x + pad, y + h1 + mm(1.8) + i * s1.lh + base(s1), l, s1)
    CV.add("</g>")
    CV.box("free", "version-stamp", x, y, w, h1 + h2)
    # subtitle block between the title and the stamp, sitting on the title's baseline
    sx0 = X0 + wt + mm(9.0)
    parts = SUBTITLE.split(": ", 1)
    sub = [parts[0] + ":", parts[1][0].upper() + parts[1][1:]] if len(parts) == 2 else [SUBTITLE]
    stats = f"{len(N)} boxes \u00b7 {len(E)} links \u00b7 {len(G)} regions"
    CV.text(sx0, y0 + CAP * sx.size + mm(0.3), stats.upper(), sx)
    for i, l in enumerate(sub):
        CV.text(sx0, by - (len(sub) - 1 - i) * ss.lh * 1.04, l, ss)
    CV.add("</g>")
    return y0 + header_height()


def _legend_rows():
    counts = collections.Counter(k for n in N for k in n["lic"])
    untagged = sum(1 for n in N if not n["lic"])
    paid = [
        ("m365", L["m365"][0]),
        ("credits", L["credits"][0] + ": 1 credit = US$0.01, pay-as-you-go"),
        ("foundry", L["foundry"][0] + ": Foundry models, billed per token"),
        ("chat", "Copilot Chat on the basic tier"),
        ("sep", L["sep"][0] + ": needs its own product licence"),
    ]
    status = [
        ("frontier", "Microsoft\u2019s Frontier early-access programme"),
        ("preview", "In private preview"),
        ("us", "US only for now"),
        ("cpc", "Needs a Copilot+ PC; it colours the hybrid boxes"),
        ("miq", "Part of the Microsoft IQ family of data sources"),
    ]
    return counts, untagged, paid, status


def draw_legend(y0: float) -> float:
    counts, untagged, paid, status = _legend_rows()
    x, w, h = X0, X1 - X0, LEG_H
    sh, sl, sb, ss = ST["leg_h"], ST["leg"], ST["leg_b"], ST["leg_s"]
    row = mm(4.42)
    CV.add('<g id="legend">')
    CV.add(f'<rect x="{n2(x)}" y="{n2(y0)}" width="{n2(w)}" height="{n2(h)}" rx="{n2(mm(3.0))}" fill="#F6F7F9"/>')
    # the licence colours as the legend's top edge
    seg = w / 5
    for i, k in enumerate(("m365", "credits", "foundry", "chat", "sep")):
        CV.add(f'<rect x="{n2(x + i * seg)}" y="{n2(y0 - mm(1.1))}" width="{n2(seg)}" height="{n2(mm(1.1))}" fill="{LIC[k]["solid"]}"/>')
    CV.box("free", "legend", x, y0 - mm(1.1), w, h + mm(1.1))
    pad = mm(4.4)
    colw = [mm(140), mm(112), mm(136)]
    xs = [x + pad]
    for cw in colw:
        xs.append(xs[-1] + cw + mm(5.4))
    ty = y0 + mm(2.9)
    y1 = ty + mm(4.3)
    for i in range(1, 4):
        CV.add(f'<path d="M{n2(xs[i] - mm(2.8))} {n2(y0 + mm(2.8))}V{n2(y0 + h - mm(2.8))}" stroke="{RULE_L}" stroke-width="2"/>')

    def head(cx, s_):
        CV.text(cx, ty + CAP * sh.size, s_, sh)

    def line(cx, yy, s_, st=sl):
        return CV.text(cx, yy + (row + CAP * st.size) / 2, s_, st)

    # column 1: how each box is paid for
    head(xs[0], "How each box is paid for")
    chipw = max(Chip(k).w for k, _ in paid) + mm(2.2)
    for i, (k, text) in enumerate(paid):
        yy = y1 + i * row
        c = Chip(k)
        c.draw(xs[0], yy + (row - c.h) / 2)
        wt = line(xs[0] + chipw, yy, text)
        line(xs[0] + chipw + wt + mm(1.8), yy, f"{counts[k]} boxes", ss)
    yy = y1 + 5 * row
    sw_, shh = mm(8.0), mm(3.3)
    sy = yy + (row - shh) / 2
    CV.add(f'<rect x="{n2(xs[0])}" y="{n2(sy)}" width="{n2(sw_)}" height="{n2(shh)}" rx="{n2(mm(0.8))}" fill="{LIC["m365"]["tint"]}" stroke="{LIC["m365"]["edge"]}" stroke-width="1.6"/>')
    CV.add(f'<rect x="{n2(xs[0])}" y="{n2(sy)}" width="{n2(mm(1.15))}" height="{n2(shh)}" fill="{LIC["m365"]["solid"]}"/>')
    CV.add(f'<rect x="{n2(xs[0] + mm(1.15))}" y="{n2(sy)}" width="{n2(mm(1.15))}" height="{n2(shh)}" fill="{LIC["credits"]["solid"]}"/>')
    wt = line(xs[0] + sw_ + mm(1.8), yy, "Two or three colours: all apply.")
    x2 = xs[0] + sw_ + mm(1.8) + wt + mm(5.0)
    CV.add(f'<rect x="{n2(x2)}" y="{n2(sy)}" width="{n2(sw_)}" height="{n2(shh)}" rx="{n2(mm(0.8))}" fill="#FFFFFF" stroke="{NONE_EDGE}" stroke-width="1.6"/>')
    CV.add(f'<rect x="{n2(x2)}" y="{n2(sy)}" width="{n2(mm(1.15))}" height="{n2(shh)}" fill="{NONE_STRIPE}"/>')
    wt = line(x2 + sw_ + mm(1.8), yy, "No tag: structural hub or placeholder")
    line(x2 + sw_ + mm(1.8) + wt + mm(1.8), yy, f"{untagged} boxes", ss)

    # column 2: status and requirements
    head(xs[1], "Status and requirements")
    chipw = max(Chip(k).w for k, _ in status) + mm(2.2)
    for i, (k, text) in enumerate(status):
        yy = y1 + i * row
        c = Chip(k)
        c.draw(xs[1], yy + (row - c.h) / 2)
        line(xs[1] + chipw, yy, text)
    yy = y1 + 5 * row
    none = [L[k][0].split(" (")[0] for k, _ in status if counts[k] == 0]
    if none:
        line(xs[1], yy, "No box carries " + " or ".join(none) + " in this edition.", ss)

    # column 3: how links are shown
    head(xs[2], f"How the {len(E)} links are shown")
    gx = xs[2]
    gw = mm(27.0)

    def sample_nest(yy):
        CV.add(f'<rect x="{n2(gx)}" y="{n2(yy + mm(0.45))}" width="{n2(mm(17))}" height="{n2(row - mm(0.9))}" rx="{n2(mm(0.9))}" fill="#FFFFFF" stroke="{RULE}" stroke-width="1.8"/>')
        CV.add(f'<path d="{rr(gx, yy + mm(0.45), mm(5.5), row - mm(0.9), tl=mm(0.9), bl=mm(0.9))}" fill="{LIC["m365"]["tint"]}"/>')
        CV.add(f'<rect x="{n2(gx + mm(7.0))}" y="{n2(yy + mm(1.1))}" width="{n2(mm(8.6))}" height="{n2(row - mm(2.2))}" rx="{n2(mm(0.6))}" fill="{LIC["sep"]["tint"]}" stroke="{LIC["sep"]["edge"]}" stroke-width="1.4"/>')

    def sample_arrow(yy):
        cy = yy + row / 2
        for bx in (gx, gx + mm(11.5)):
            CV.add(f'<rect x="{n2(bx)}" y="{n2(yy + mm(0.8))}" width="{n2(mm(5.5))}" height="{n2(row - mm(1.6))}" rx="{n2(mm(0.6))}" fill="#FFFFFF" stroke="{RULE}" stroke-width="1.6"/>')
        CV.add(connector_svg([(gx + mm(5.5), cy), (gx + mm(11.5), cy)], check=False))

    def sample_rail(yy):
        cy = yy + row / 2
        CV.add(f'<path d="M{n2(gx + mm(1.0))} {n2(yy)}V{n2(yy + row)}" stroke="{NAVY}" stroke-width="{n2(RAIL_W)}"/>')
        CV.add(connector_svg([(gx + mm(1.0), cy), (gx + mm(11.5), cy)], width=RAIL_BRANCH, head=mm(2.6), colour=NAVY, check=False))
        CV.add(f'<rect x="{n2(gx + mm(11.5))}" y="{n2(yy + mm(0.8))}" width="{n2(mm(5.5))}" height="{n2(row - mm(1.6))}" rx="{n2(mm(0.6))}" fill="#FFFFFF" stroke="{RULE}" stroke-width="1.6"/>')

    def sample_pill(yy, tbc):
        p_ = Pill("User", "Work IQ" if not tbc else "Sovereignty", tbc)
        p_.edges = []
        p_.draw(gx, yy + (row - p_.h) / 2)
        return p_.w

    def sample_flag(yy):
        bx, by_, bw, bh = gx, yy + mm(0.5), mm(12.0), row - mm(1.0)
        CV.add(f'<rect x="{n2(bx)}" y="{n2(by_)}" width="{n2(bw)}" height="{n2(bh)}" rx="{n2(mm(0.8))}" fill="#FFFFFF" stroke="{NONE_EDGE}" stroke-width="1.6"/>')
        ff = bh * 0.8
        CV.add(f'<path d="M{n2(bx + bw - ff)} {n2(by_)}H{n2(bx + bw)}V{n2(by_ + ff)}Z" fill="{WATCH}"/>')

    notes = [
        (sample_nest, "A box in another box\u2019s tray is linked to it."),
        (sample_arrow, "An arrow links two neighbours."),
        (sample_rail, f"The navy rail carries the User\u2019s {NUMBER_WORD.get(len(RAIL_EDGES), len(RAIL_EDGES))} links."),
        (lambda yy: sample_pill(yy, False), "Link to a box elsewhere; the number is its region."),
        (lambda yy: sample_pill(yy, True), "Dashed: a link still to confirm."),
        (sample_flag, "Black corner flag: watch. The box says what for."),
    ]
    gw = max(gw, Pill("User", "Sovereignty", True).w + mm(2.6))      # captions line up after the widest sample
    for i, (fn, text) in enumerate(notes):
        yy = y1 + i * row
        fn(yy)
        line(gx + gw, yy, text)

    # column 4: to confirm and watch
    cx = xs[3]
    cw = x + w - pad - cx
    head(cx, "Watch list and regions")
    watch = [n["id"] for n in N if n["res"]]
    dashed = [(a, b) for a, b, t in E if t]
    yy = y1
    pitch = row * 0.93
    arrow = NBSP + "\u2192" + NBSP
    for lead, items in ((f"Watch ({len(watch)} boxes):", [f"{label_of(a)}{NBSP}({region_of(a)})" for a in sorted(watch, key=region_of)]),
                        (f"To confirm ({len(dashed)} links):", [f"{label_of(a)}{arrow}{label_of(b)}" for a, b in sorted(dashed, key=lambda e: region_of(e[0]))])):
        wl = tw(lead, sb) + mm(1.6)
        lines = wrap("; ".join(items) + ".", sl, cw, first_indent=wl)
        CV.text(cx, yy + (row + CAP * sb.size) / 2, lead, sb)
        for i, ln in enumerate(lines):
            CV.text(cx + (wl if i == 0 else 0.0), yy + i * pitch + (row + CAP * sl.size) / 2, ln, sl)
        yy += len(lines) * pitch + mm(0.55)
    # the nine regions, in reading order
    atoms = [Word("Regions:", "leg_b", gap_after=mm(1.6))]
    for key, num in sorted(REGION_NUM.items(), key=lambda kv: kv[1]):
        atoms.append(Group([Badge(num, fill=NAVY), Word(REGION_LABEL[key], "leg")], gap_after=mm(2.8)))
    rows, _ = flow(atoms, cw, mm(1.0), pitch)
    for a, ax, ay in rows:
        a.draw(cx + ax, yy + ay + (pitch - a.h) / 2 + mm(0.2))
    CV.add("</g>")
    return y0 + h


def draw_footer(y0: float):
    sf, sb = ST["foot"], ST["foot_b"]
    CV.add('<g id="footer">')
    CV.add(f'<path d="M{n2(X0)} {n2(y0)}H{n2(X1)}" stroke="{NAVY}" stroke-width="4"/>')
    y = y0 + mm(1.7)
    rows = [("Licence", LICENCE_LINE), ("Disclaimer", DISCLAIMER), ("Source", SOURCE_LINE.format(date=FACT_CHECKED))]
    lw = max(tw(a, sb) for a, _ in rows) + mm(3.0)
    for i, (lab, text) in enumerate(rows):
        CV.text(X0, y + i * sf.lh + base(sf), lab, sb)
        CV.text(X0 + lw, y + i * sf.lh + base(sf), text, sf)
    stamp = f"{TITLE} \u00b7 Version {VERSION} \u00b7 Edition: {EDITION} \u00b7 Built with {BUILT_WITH}"
    CV.text(X1, y + 2 * sf.lh + base(sf), stamp, sb, anchor="end")
    CV.text(X1, y + 1 * sf.lh + base(sf), "A1 portrait, 594 \u00d7 841 mm \u00b7 set in Inter", ST["leg_s"], anchor="end")
    CV.add("</g>")


# ═════════════════════════════════════════════════════════════════════════════
#  12. CONNECTORS: the User rail and the arrows between neighbours
# ═════════════════════════════════════════════════════════════════════════════
RAIL_W = mm(1.5)
RAIL_BRANCH = mm(1.0)
LINE_W = mm(0.6)


def connector_svg(pts, width=None, head=None, colour=INK, dashed=False, edges=(), ends=(), check=True, gid=None) -> str:
    """Orthogonal polyline with an arrowhead at its end."""
    width = LINE_W if width is None else width
    head = mm(2.4) if head is None else head
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    L_ = math.hypot(x2 - x1, y2 - y1) or 1.0
    ux, uy = (x2 - x1) / L_, (y2 - y1) / L_
    bx, by = x2 - ux * head, y2 - uy * head
    hw = head * 0.42
    line = pts[:-1] + [(bx + ux * 0.5, by + uy * 0.5)]
    d = "M" + "L".join(f"{n2(px)} {n2(py)}" for px, py in line)
    dash = f' stroke-dasharray="{n2(mm(1.3))} {n2(mm(0.9))}"' if dashed else ""
    tri = (f"M{n2(x2)} {n2(y2)}L{n2(bx - uy * hw)} {n2(by + ux * hw)}L{n2(bx + uy * hw)} {n2(by - ux * hw)}Z")
    if check:
        CV.conns.append({"pts": list(pts), "edges": list(edges), "ends": list(ends), "w": width})
    ida = f' id="{gid}"' if gid else ""
    de = f' data-edge="{esc(" | ".join(a + ">" + b for a, b in edges))}"' if edges else ""
    return (f'<g class="edge"{ida}{de}><path d="{d}" fill="none" stroke="{colour}" stroke-width="{n2(width)}" '
            f'stroke-linejoin="round"{dash}/><path d="{tri}" fill="{colour}"/></g>')


def rect_of(nid, part="frame"):
    x, y, w, h = CV.geo[nid][part]
    return x, y, x + w, y + h


def _anchor(lo, hi, off):
    """Point on an edge: None is the middle; a positive offset (mm) counts from the start, a negative one from the end."""
    if off is None:
        return (lo + hi) / 2
    return lo + mm(off) if off >= 0 else hi + mm(off)


def connect(a, b, pa="frame", pb="frame", frac=0.5, comb=False, dashed=False, ya=None, yb=None, below=None):
    """Arrow from box a to box b: straight where they face each other, one elbow in the gap otherwise.
    comb=True makes several arrows into the same box share one trunk in the gap."""
    ax0, ay0, ax1, ay1 = rect_of(a, pa)
    bx0, by0, bx1, by1 = rect_of(b, pb)
    e = (a, b)
    eps = 0.5
    if ax1 <= bx0 + eps or bx1 <= ax0 + eps:               # side by side
        right = ax1 <= bx0 + eps
        xs, xe = (ax1, bx0) if right else (ax0, bx1)
        lo, hi = max(ay0, by0), min(ay1, by1)
        if comb:
            ys, ye = _anchor(ay0, ay1, ya), _anchor(by0, by1, yb)
            if below:                                       # leave the source below another box's header zone
                ys = min(max(ys, rect_of(below, "head")[3] + mm(2.2)), ay1 - mm(1.2))
        elif hi - lo >= mm(3.0):
            ys = ye = lo + (hi - lo) * frac
        else:
            ys, ye = (ay0 + ay1) / 2, (by0 + by1) / 2
        if abs(ys - ye) < 1.0:
            pts = [(xs, ys), (xe, ys)]
        else:
            xm = (xs + xe) / 2
            pts = [(xs, ys), (xm, ys), (xm, ye), (xe, ye)]
    else:                                                    # one above the other
        down = ay1 <= by0 + eps
        ys, ye = (ay1, by0) if down else (ay0, by1)
        lo, hi = max(ax0, bx0), min(ax1, bx1)
        if hi - lo >= mm(3.0):
            xs = xe = lo + (hi - lo) * frac
        else:
            xs, xe = (ax0 + ax1) / 2, (bx0 + bx1) / 2
        if abs(xs - xe) < 1.0:
            pts = [(xs, ys), (xs, ye)]
        else:
            ym = (ys + ye) / 2
            pts = [(xs, ys), (xs, ym), (xe, ym), (xe, ye)]
    CV.over.append(connector_svg(pts, dashed=dashed or e in TBC, edges=[e], ends=[a, b], gid=f"e-{slug(a)}--{slug(b)}"))
    CV.shown.setdefault(e, []).append(("arrow", ""))


def draw_rail(user_bar):
    """The User's five links: a rail down the left margin with a branch into each entry point."""
    ux0, uy0, ux1, uy1 = rect_of("User")
    xr = X0 + mm(5.0)
    stops = []
    for a, b in RAIL_EDGES:
        hx0, hy0, hx1, hy1 = rect_of(b, "head")
        stops.append((min(hy0 + mm(8.5), (hy0 + hy1) / 2), hx0, b))
    stops.sort()
    y_end = stops[-1][0]
    # name the ways in on the User bar, in the order the rail reaches them
    sc = ST["user_c"]
    count = NUMBER_WORD.get(len(stops), str(len(stops))).capitalize()
    ways = " \u00b7 ".join(label_of(b) for _, _, b in stops)
    CV.owner.append("User")
    CV.text(ux1 - mm(5.0), (uy0 + uy1) / 2 + CAP * sc.size / 2, f"{count} ways in, down the rail: {ways}", sc,
            anchor="end", sink=CV.over)
    CV.owner.pop()
    out = ['<g id="user-rail" class="edge">',
           f'<path d="M{n2(xr)} {n2(uy1 - mm(1.0))}V{n2(y_end)}" stroke="{NAVY}" stroke-width="{n2(RAIL_W)}" fill="none" stroke-linecap="round"/>']
    CV.conns.append({"pts": [(xr, uy1), (xr, y_end)], "edges": list(RAIL_EDGES), "ends": ["User"], "w": RAIL_W})
    for ys, bx0, b in stops:
        out.append(connector_svg([(xr, ys), (bx0, ys)], width=RAIL_BRANCH, head=mm(2.8), colour=NAVY,
                                 edges=[("User", b)], ends=["User", b], gid=f"e-user--{slug(b)}"))
        out.append(f'<circle cx="{n2(xr)}" cy="{n2(ys)}" r="{n2(mm(1.3))}" fill="#FFFFFF" stroke="{NAVY}" stroke-width="{n2(mm(0.7))}"/>')
        CV.shown.setdefault(("User", b), []).append(("rail", ""))
    out.append("</g>")
    CV.over.extend(out)


def draw_connectors():
    for (a, b), spec in ARROWS.items():
        connect(a, b, **spec)


# ═════════════════════════════════════════════════════════════════════════════
#  13. BUILD
# ═════════════════════════════════════════════════════════════════════════════
def measure(scale: float):
    """Build the trees at a type scale and return them with their natural heights."""
    build_styles(scale)
    OVERFLOW.clear()
    SQUEEZED.clear()
    reg = build_regions()
    for it in reg.values():
        set_depths(it)
    pairs = set()
    for it in reg.values():
        for sub in it.walk():
            if hasattr(sub, "nest_pairs"):
                pairs |= sub.nest_pairs()
    problems = plan_edges(pairs)
    wide, narrow = X1 - X0, X1 - XR
    widths = {"r2": narrow, "r3": narrow, "r4": narrow, "r5": narrow, "band": wide, "r89": wide}
    nats = {k: reg[k].nat(widths[k]) for k in reg}
    return reg, widths, nats, problems


def build(scale: float | None = None, report=False):
    global CV
    # fixed furniture first, to know how much height the map gets
    build_styles(1.0)
    y_leg = MT + header_height() + mm(4.6)
    y_user = y_leg + LEG_H + mm(3.6)
    user_h = USER_H
    y_map = y_user + user_h + RGAP
    y_foot = PH - MB - FOOT_H
    avail = y_foot - mm(3.2) - y_map
    order = ["r2", "r3", "r4", "r5", "band", "r89"]

    def total(s):
        reg, widths, nats, problems = measure(s)
        return sum(nats.values()) + RGAP * (len(order) - 1)

    floor = MIN_PT / 8.7 + 0.001                 # descriptions never go below MIN_PT
    if scale is None:
        lo, hi = floor, 1.30
        for _ in range(11):
            mid = (lo + hi) / 2
            if total(mid) <= avail:
                lo = mid
            else:
                hi = mid
        scale = math.floor(lo * 1000) / 1000.0
        # line breaks make the height a step function of the scale: look a little further for a larger fit
        for k in range(25, 0, -1):
            if total(scale + k * 0.001) <= avail:
                scale = round(scale + k * 0.001, 3)
                break
    reg, widths, nats, problems = measure(scale)
    need = sum(nats.values()) + RGAP * (len(order) - 1)
    spare = avail - need
    CV = Canvas()
    CV.scale = scale
    CV.fit = {"avail": avail, "need": need, "spare": spare, "nats": nats}
    CV.problems = problems
    if spare < -0.5:
        CV.problems.append(f"the map is {-spare / U:.1f} mm too tall for the page at type scale {scale:.3f}")
    y_head_end = draw_header(MT)
    draw_legend(y_leg)
    ub = UserBar()
    ub.place(X0, y_user, X1 - X0, user_h)
    ub.draw()
    y = y_map
    tot = sum(nats.values())
    for k in order:
        h = nats[k] + max(0.0, spare) * nats[k] / tot
        x = XR if widths[k] < X1 - X0 - 1 else X0
        reg[k].place(x, y, widths[k], h)
        reg[k].draw()
        y += h + RGAP
    draw_rail(ub)
    draw_connectors()
    draw_footer(y_foot)
    CV.reg = reg
    if report:
        print_report(reg, order)
    return CV


def print_report(reg, order):
    def rec(item, depth):
        if depth > 5:
            return
        nat = item.nat(item.w) if item.w else 0
        if isinstance(item, (Card,)) and depth > 4:
            return
        print(f"{'  ' * depth}{item.label():34s} w {item.w / U:6.1f}  nat {nat / U:6.1f}  given {item.h / U:6.1f}  spare {(item.h - nat) / U:5.1f}")
        for k in item.kids():
            rec(k, depth + 1)
    for k in order:
        rec(reg[k], 0)


def font_faces(cv: Canvas) -> str:
    """Subset every Inter face to the characters on the poster and embed it, so that a browser shows the
    SVG as laid out even where Inter is not installed. (librsvg and editors use the installed font.)"""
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


def css(cv: Canvas, embed_fonts: bool) -> str:
    rules = [font_faces(cv)] if embed_fonts else []
    rules.append(f"text{{font-family:{FONT_STACK};fill:{INK}}}")
    rules += [st.css() for st in ST.values()]
    return "\n".join(rules)


def render_svg(cv: Canvas, embed_fonts: bool = True) -> str:
    desc = (f"A1 portrait architecture poster. Version {VERSION}. Edition: {EDITION}. Built with {BUILT_WITH}. "
            f"Generated by build_poster_v2.py from index.html and Microsoft_Copilot_Architecture_Map.md. "
            f"{len(N)} nodes, {len(E)} links. Set in Inter: the subsets a browser needs are embedded; install "
            f"Inter 4 before editing the text in a drawing program. 10 units = 1 mm.")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="594mm" height="841mm" viewBox="0 0 {n2(PW)} {n2(PH)}" '
           f'font-family="{FONT_STACK}">',
           f"<title>{esc(TITLE)}: {esc(SUBTITLE)}. Version {VERSION}, {esc(EDITION)}</title>",
           f"<desc>{esc(desc)}</desc>",
           "<style>" + css(cv, embed_fonts) + "</style>",
           "<defs>" + "".join(LOGOS.defs) + "</defs>",
           f'<rect id="page" width="{n2(PW)}" height="{n2(PH)}" fill="{PAGE}"/>']
    out.extend(cv.parts)
    out.append('<g id="connectors">')
    out.extend(cv.over)
    out.append("</g>")
    out.append("</svg>")
    svg = "\n".join(out)
    return svg


# ═════════════════════════════════════════════════════════════════════════════
#  14. CHECKS
# ═════════════════════════════════════════════════════════════════════════════
KIND_WORDS = {"nest": "nesting", "arrow": "arrow", "rail": "user rail", "tag": "link tag", "group tag": "shared link tag"}


def edge_table(cv: Canvas):
    """How every source edge is shown: [(a, b, tbc, kind, detail, ok)]."""
    rows = []
    for a, b, tbc in E:
        e = (a, b)
        plan = PLAN.get(e)
        shown = cv.shown.get(e, [])
        if plan == "nest":
            ok = frozenset(e) in NEST and cv.placed[a] == 1 and cv.placed[b] == 1 and not shown
            fa, fb = cv.geo.get(a, {}).get("frame"), cv.geo.get(b, {}).get("frame")
            inside = None
            if fa and fb:
                def within(p, q):
                    return p[0] >= q[0] - 1 and p[1] >= q[1] - 1 and p[0] + p[2] <= q[0] + q[2] + 1 and p[1] + p[3] <= q[1] + q[3] + 1
                inside = (b, a) if within(fb, fa) else ((a, b) if within(fa, fb) else None)
            ok = ok and inside is not None
            detail = f"{inside[0]} sits in the tray of {inside[1]}" if inside else "not nested"
            rows.append((a, b, tbc, "nest", detail, ok))
        else:
            kinds = [k for k, _ in shown]
            ok = len(shown) == 1 and kinds[0] == plan
            detail = {"arrow": "arrow between the two boxes", "rail": "branch of the User rail",
                      "tag": f"tag in {a}", "group tag": f"tag shared by a group, in {shown[0][1] if shown else '?'}"}.get(plan, "?")
            rows.append((a, b, tbc, plan, detail, ok))
    return rows


def check_data(cv: Canvas, svg: str) -> list[str]:
    bad = list(cv.problems)
    # ── nodes: every id of N is on the page exactly once
    for n in N:
        c = cv.placed[n["id"]]
        if c != 1:
            bad.append(f"node drawn {c} times: {n['id']}")
    for k in cv.placed:
        if k not in NODE:
            bad.append(f"unknown node drawn: {k}")
    ids = collections.Counter(html.unescape(m) for m in re.findall(r'data-node="([^"]*)"', svg))
    for n in N:
        if ids[n["id"]] != 1:
            bad.append(f"node id appears {ids[n['id']]} times in the SVG: {n['id']}")
    by_owner = collections.defaultdict(list)
    for t in cv.texts:
        by_owner[t["owner"]].append(t["s"].replace(NBSP, " "))
    for n in N:
        words = label_of(n["id"]).split()
        blob = " ".join(by_owner.get(n["id"], []))
        if not all(w in blob for w in words):
            bad.append(f"label not printed: {n['id']}")
        tags_attr = re.search(r'data-node="' + re.escape(esc(n["id"])) + r'"[^>]*data-tags="([^"]*)"', svg)
        if not tags_attr or tags_attr.group(1).split() != n["lic"]:
            bad.append(f"tags differ from the source: {n['id']}")
        for k in chip_keys(n):
            lab = (LIC.get(k) or STATUS[k])["chip"]
            if lab not in by_owner.get(n["id"], []):
                bad.append(f"tag chip missing: {n['id']} / {lab}")
        if n["res"] and "WATCH" not in by_owner.get(n["id"], []):
            bad.append(f"watch flag missing: {n['id']}")
    # ── wording: every description and every watch note is on the page in full
    def squash(t):
        return re.sub(r"\s+", "", t.replace(NBSP, " "))

    minis = {it.nid for reg in cv.reg.values() for it in reg.walk() if isinstance(it, Card) and it.level == "mini"}
    everything = squash(" ".join(t["s"] for t in cv.texts)).upper()
    for n in N:
        got = squash(" ".join(by_owner.get(n["id"], [])))
        if n["id"] in minis:                       # one caption carries the description the group shares
            if squash(tidy(n["d"])).rstrip(".").upper() not in everything:
                bad.append(f"shared description not printed: {n['id']}")
        elif squash(tidy(n["d"])) not in got:
            bad.append(f"description not printed in full: {n['id']}")
        if n["res"] and squash(tidy(n["res"])) not in got:
            bad.append(f"watch note not printed in full: {n['id']}")
    # ── edges: every edge of E is shown exactly once, nothing else is shown
    for a, b, tbc, kind, detail, ok in edge_table(cv):
        if not ok:
            bad.append(f"edge not shown as planned ({kind}): {a} > {b}")
    for e in cv.shown:
        if e not in EDGESET:
            bad.append(f"a link is drawn that is not in the data: {e}")
    # ── a self-contained, script-free file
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
    # ── Alex's rules
    printed = " ".join(t["s"] for t in cv.texts)
    for pat in MODEL_NAME_PATTERNS:
        m = re.search(pat, printed.replace(f"Built with {BUILT_WITH}", ""))
        if m:
            bad.append(f"a specific model is named: {m.group(0)}")
    edp = "Enterprise Data Protection"
    if any(edp in e for e in cv.shown) or any(edp in pair for pair in NEST) or any(edp in e for e in EDGESET):
        bad.append("Enterprise Data Protection must have no links")
    if any("residency" in n["id"].lower() for n in N):
        bad.append("there must be no data-residency node")
    for req in (f"Version {VERSION}", f"Edition: {EDITION}", f"Built with {BUILT_WITH}", LICENCE_LINE, DISCLAIMER,
                SOURCE_LINE.format(date=FACT_CHECKED), TITLE, "1 credit = US$0.01"):
        if req not in printed:
            bad.append(f"required text missing: {req[:50]}")
    smallest = min(st.size for st in ST.values()) / pt(1)
    if smallest < 7.0 - 1e-6:
        bad.append(f"text smaller than 7 pt: {smallest:.2f} pt")
    return bad


def _hit(a, b, pad=0.0):
    return a["x0"] < b["x1"] - pad and b["x0"] < a["x1"] - pad and a["y0"] < b["y1"] - pad and b["y0"] < a["y1"] - pad


def _inside(a, b, tol=0.6):
    return a["x0"] >= b["x0"] - tol and a["y0"] >= b["y0"] - tol and a["x1"] <= b["x1"] + tol and a["y1"] <= b["y1"] + tol


VENN_OK = {frozenset(("Model Choice", "Foundry Model Catalogue"))}


def check_geometry(cv: Canvas) -> list[str]:
    bad = []
    for nid, s, by in OVERFLOW:
        bad.append(f"text wider than its column by {by / U:.1f} mm: {nid}: {s}")
    for name, need, got in SQUEEZED:
        bad.append(f"box shorter than its content ({need / U:.1f} mm needed, {got / U:.1f} given): {name}")
    page = {"x0": X0 - mm(1.5), "y0": MT - mm(1.5), "x1": X1 + mm(1.5), "y1": PH - MB + mm(1.5)}
    frames = collections.defaultdict(list)
    for b in cv.boxes:
        if b["kind"] in ("card", "hub", "head"):
            frames[b["id"]].append(b)
    # 1 text stays on the page and inside the box of its node (its tray or its header zone)
    for t in cv.texts:
        if not _inside(t, page):
            bad.append(f"text outside the page margins: {t['s'][:40]}")
        o = t["owner"]
        if o and o in frames and not any(_inside(t, f, tol=0.5) for f in frames[o]):
            bad.append(f"text outside its box: {o}: {t['s'][:40]}")
    # 2 no text on top of other text
    ts = sorted(cv.texts, key=lambda t: t["y0"])
    for i, a in enumerate(ts):
        for b in ts[i + 1:]:
            if b["y0"] >= a["y1"]:
                break
            if _hit(a, b, pad=2.0):
                bad.append(f"text overlaps text: '{a['s'][:30]}' / '{b['s'][:30]}'")
    # 3 no text on a box that is not its own
    solid = [b for b in cv.boxes if b["kind"] in ("card", "head")]
    for t in cv.texts:
        for b in solid:
            if b["id"] != t["owner"] and _hit(t, b, pad=1.0):
                bad.append(f"text on another box: '{t['s'][:30]}' on {b['id']}")
    # 4 boxes: either one holds the other or they are apart
    bs = [b for b in cv.boxes if b["kind"] in ("card", "hub", "head", "free", "region")]
    holds = ("hub", "region")                      # only trays and regions may hold other boxes
    for i, a in enumerate(bs):
        for b in bs[i + 1:]:
            if a["id"] == b["id"] or not _hit(a, b, pad=0.5):
                continue
            if frozenset((a["id"], b["id"])) in VENN_OK:
                continue
            if _inside(a, b) and b["kind"] in holds:
                continue
            if _inside(b, a) and a["kind"] in holds:
                continue
            bad.append(f"boxes overlap: {a['kind']} {a['id']} / {b['kind']} {b['id']}")
    for b in bs:
        if not _inside(b, page):
            bad.append(f"box outside the page margins: {b['id']}")
    # 5 connectors do not run through boxes or text
    for c in cv.conns:
        pts = c["pts"]
        half = c["w"] / 2 + mm(0.6)
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            seg = {"x0": min(xa, xb) - half, "x1": max(xa, xb) + half, "y0": min(ya, yb) - half, "y1": max(ya, yb) + half}
            for b in solid:
                if b["id"] in c["ends"]:
                    continue
                if _hit(seg, b, pad=0.5):
                    bad.append(f"connector {c['edges'][:1]} runs through {b['id']}")
            for t in cv.texts:
                if _hit(seg, t, pad=0.5):
                    bad.append(f"connector {c['edges'][:1]} runs through text '{t['s'][:30]}'")
    return bad


def check_rendered(cv: Canvas) -> list[str]:
    """Read the words back out of the PDF and compare where each line of text ends with where it was planned."""
    if not shutil.which("pdftotext") or not OUT_PDF.exists():
        return ["pdftotext or the PDF is missing: rendered-text check not run"]
    xml = subprocess.run(["pdftotext", "-bbox", str(OUT_PDF), "-"], capture_output=True, text=True, check=True).stdout
    k = 25.4 / 72.0 * U
    words = [(float(a) * k, float(b) * k, float(c) * k, float(d) * k, html.unescape(t))
             for a, b, c, d, t in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', xml)]
    if len(words) < 500:
        return [f"only {len(words)} words found in the PDF"]
    buckets = collections.defaultdict(list)
    for wd in words:
        buckets[int(((wd[1] + wd[3]) / 2) // 100)].append(wd)
    bad, checked, worst, devs = [], 0, 0.0, []
    for t in cv.texts:
        if not re.search(r"\w", t["s"]) or t["x1"] - t["x0"] < mm(3):
            continue
        cy = (t["y0"] + t["y1"]) / 2
        cand = []
        for bk in (int(cy // 100) - 1, int(cy // 100), int(cy // 100) + 1):
            for wd in buckets.get(bk, ()):
                wy = (wd[1] + wd[3]) / 2
                wx = (wd[0] + wd[2]) / 2
                if t["y0"] - 4 <= wy <= t["y1"] + 4 and t["x0"] - 6 <= wx <= t["x1"] + 6:
                    cand.append(wd)
        if not cand:
            bad.append(f"text not found in the PDF: '{t['s'][:40]}'")
            continue
        checked += 1
        right = max(wd[2] for wd in cand)
        left = min(wd[0] for wd in cand)
        dev = max(abs(right - t["x1"]), abs(left - t["x0"]))
        worst = max(worst, dev)
        devs.append((dev, t["s"][:40], t["st"]))
        if dev > mm(0.9):
            bad.append(f"rendered text is {dev / U:.2f} mm off its planned extent: '{t['s'][:40]}'")
    cv.rendered = (checked, len(words), worst)
    cv.devs = sorted(devs, reverse=True)[:8]
    return bad


# ═════════════════════════════════════════════════════════════════════════════
#  15. EXPORT AND MAIN
# ═════════════════════════════════════════════════════════════════════════════
def export(svg: str, png_long_edge=2400):
    if not shutil.which("rsvg-convert"):
        raise SystemExit("rsvg-convert (librsvg) is needed for the PDF and the PNG preview")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(OUT_PDF), str(OUT_SVG)], check=True)
    subprocess.run(["rsvg-convert", "-h", str(png_long_edge), "-a", "-b", "white", "-o", str(OUT_PNG), str(OUT_SVG)], check=True)
    try:
        import pikepdf
        with pikepdf.open(str(OUT_PDF), allow_overwriting_input=True) as pdf:
            pdf.docinfo["/Title"] = f"{TITLE}: {SUBTITLE}"
            pdf.docinfo["/Subject"] = f"A1 architecture poster. Version {VERSION}. Edition: {EDITION}. Built with {BUILT_WITH}."
            pdf.docinfo["/Author"] = "Built from the Copilot Architectural Brain by Alex"
            pdf.docinfo["/Keywords"] = "Microsoft Copilot, Microsoft 365 Copilot, Copilot Studio, Foundry, architecture, licensing"
            pdf.save(str(OUT_PDF))
    except Exception as ex:  # pragma: no cover
        print("note: PDF properties not written:", ex)


def write_edges(cv: Canvas):
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["source", "target", "to_confirm", "shown_as", "detail"])
        for a, b, tbc, kind, detail, ok in edge_table(cv):
            wr.writerow([a, b, "yes" if tbc else "", KIND_WORDS.get(kind, kind), detail])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="run the geometry and rendered-text checks; fail on any problem")
    ap.add_argument("--svg-only", action="store_true", help="write the SVG only")
    ap.add_argument("--report", action="store_true", help="print the layout tree with natural and given heights")
    ap.add_argument("--scale", type=float, default=None, help="force the type scale instead of fitting the page")
    ap.add_argument("--no-embed-fonts", action="store_true", help="leave the Inter subsets out of the SVG")
    args = ap.parse_args()

    cv = build(args.scale, report=args.report)
    svg = render_svg(cv, embed_fonts=not args.no_embed_fonts)
    OUT_SVG.write_text(svg, encoding="utf-8")
    write_edges(cv)
    fit = cv.fit
    print(f"{TITLE} · Version {VERSION} · Edition: {EDITION} · Built with {BUILT_WITH}")
    print(f"fonts: Inter via {FONTS.shaper}; type scale {cv.scale:.3f} "
          f"(descriptions {ST['desc'].size / pt(1):.2f} pt, smallest text {min(s.size for s in ST.values()) / pt(1):.2f} pt)")
    print(f"map height: {fit['need'] / U:.1f} mm needed of {fit['avail'] / U:.1f} mm; spare {fit['spare'] / U:.1f} mm")
    print(f"wrote {OUT_SVG.name} ({len(svg) / 1024:.0f} kB)")

    bad = check_data(cv, svg)
    rows = edge_table(cv)
    kinds = collections.Counter(r[3] for r in rows)
    print(f"\nnodes: {len(N)} in the source, {sum(1 for n in N if cv.placed[n['id']] == 1)} drawn exactly once")
    print(f"edges: {len(E)} in the source, {sum(1 for r in rows if r[5])} shown: " +
          ", ".join(f"{KIND_WORDS[k]} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])))
    print(f"to confirm: {sum(1 for r in rows if r[2])} dashed links, {sum(1 for n in N if n['res'])} watch flags")
    if not args.svg_only:
        export(svg)
        print(f"wrote {OUT_PDF.name}, {OUT_PNG.name}, {OUT_CSV.name}")
    if args.check:
        geo = check_geometry(cv)
        print(f"\ngeometry: {len(cv.texts)} text lines, {len(cv.boxes)} boxes, {len(cv.conns)} connectors checked")
        bad += geo
        if not args.svg_only:
            ren = check_rendered(cv)
            if hasattr(cv, "rendered"):
                c, w, worst = cv.rendered
                print(f"rendered: {c} text lines matched against {w} words in the PDF; largest deviation {worst / U:.2f} mm")
            bad += ren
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
