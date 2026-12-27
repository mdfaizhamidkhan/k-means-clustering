"""Build kmeans_clustering_presentation.pptx (run make_assets.py first)."""
import math
from pathlib import Path

import numpy as np
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from narration import NOTES, note_text, write_txt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "kmeans_clustering_presentation.pptx"

NAVY, PANEL, EDGE, GRID = "080D1B", "111A31", "263556", "1E2A48"
BLUE, CYAN, PURPLE, ORANGE, GREEN = "3B82F6", "22D3EE", "8B5CF6", "FB923C", "34D399"
ROYAL, PINK, WHITE, MUTED, GREY = "2563EB", "F472B6", "FFFFFF", "9FB0CC", "8290AD"
CL = [BLUE, ORANGE, PURPLE]
HEAD, BODY = "Poppins", "Inter"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def rgb(h):
    return RGBColor.from_string(h)


# ====================================================================== theme
def set_theme():
    part = prs.slide_master.part.part_related_by(RT.THEME)
    root = etree.fromstring(part.blob)
    scheme = root.find(".//" + qn("a:clrScheme"))
    colours = dict(dk1=NAVY, lt1=WHITE, dk2=PANEL, lt2="C9D4EA", accent1=ROYAL, accent2=CYAN,
                   accent3=PURPLE, accent4=ORANGE, accent5=GREEN, accent6=PINK, hlink=CYAN, folHlink=PURPLE)
    for name, val in colours.items():
        el = scheme.find(qn(f"a:{name}"))
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, qn("a:srgbClr"), val=val)
    fonts = root.find(".//" + qn("a:fontScheme"))
    fonts.find(qn("a:majorFont")).find(qn("a:latin")).set("typeface", HEAD)
    fonts.find(qn("a:minorFont")).find(qn("a:latin")).set("typeface", BODY)
    part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# ================================================================== primitives
def style_run(run, size, color=WHITE, bold=False, font=BODY):
    f = run.font
    f.size, f.bold, f.name = Pt(size), bold, font
    f.color.rgb = rgb(color)


def fill_tf(tf, content, size, color=WHITE, bold=False, font=BODY, align=PP_ALIGN.LEFT,
            space=0, line=None):
    """content: str (newline = paragraph) or list of paragraphs, each a str or list of (text, overrides)."""
    paras = content.split("\n") if isinstance(content, str) else content
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        if line:
            p.line_spacing = line
        for chunk in ([(para, {})] if isinstance(para, str) else para):
            text, o = chunk
            r = p.add_run()
            r.text = text
            style_run(r, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("font", font))


def text(s, x, y, w, h, content, size=16, anchor=MSO_ANCHOR.TOP, **kw):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    fill_tf(tf, content, size, **kw)
    return tb


def shape(s, kind, x, y, w, h, fill=None, line=None, lw=1.0, alpha=None, dash=False):
    sp = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    st = sp._element.find(qn("p:style"))
    if st is not None:  # drop theme effects (shadows)
        sp._element.remove(st)
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = rgb(fill)
        if alpha is not None:
            clr = sp.fill.fore_color._xFill.find(qn("a:srgbClr"))
            etree.SubElement(clr, qn("a:alpha"), val=str(int(alpha * 100000)))
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line)
        sp.line.width = Pt(lw)
        if dash:
            sp.line.dash_style = 4
    else:
        sp.line.fill.background()
    return sp


def card(s, x, y, w, h, fill=PANEL, line=EDGE, lw=1.0, radius=0.12, alpha=None):
    sp = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, lw, alpha)
    sp.adjustments[0] = min(0.5, radius / min(w, h))
    return sp


def label(sp, content, size, color=WHITE, bold=True, font=BODY, align=PP_ALIGN.CENTER, margin=0.04):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = 0
    fill_tf(tf, content, size, color=color, bold=bold, font=font, align=align)
    return sp


def pill(s, x, y, w, h, content, color, size=14, fill=PANEL, font=BODY):
    return label(card(s, x, y, w, h, fill=fill, line=color, lw=1.5, radius=h / 2), content, size, font=font)


def line(s, x1, y1, x2, y2, color, width=1.5, arrow=False, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    st = c._element.find(qn("p:style"))
    if st is not None:
        c._element.remove(st)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = 4
    if arrow:
        ln = c.line._get_or_add_ln()
        etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def picture(s, name, x, y, w=None, h=None, alt=""):
    pic = s.shapes.add_picture(str(ASSETS / name), Inches(x), Inches(y),
                               Inches(w) if w else None, Inches(h) if h else None)
    pic._element.find(qn("p:nvPicPr")).find(qn("p:cNvPr")).set("descr", alt or name)
    return pic


def formula(s, name, cx, cy, max_w, max_h, align="center"):
    iw, ih = Image.open(ASSETS / f"f_{name}.png").size
    k = min(max_w / iw, max_h / ih)
    w, h = iw * k, ih * k
    x = cx - w / 2 if align == "center" else cx
    return picture(s, f"f_{name}.png", x, cy - h / 2, w, h, alt=f"Formula: {name}")


def new_slide(title=None, kicker=None, bg="bg_content.png"):
    s = prs.slides.add_slide(prs.slide_layouts[5])  # Title Only
    bgpic = picture(s, bg, 0, 0, 13.333, 7.5, alt="Dark navy background")
    tree = s.shapes._spTree
    tree.remove(bgpic._element)
    tree.insert(2, bgpic._element)
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.62), Inches(12.1), Inches(0.72)
    if title is None:
        return s
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fill_tf(tf, title, 32, bold=True, font=HEAD)
    text(s, 0.6, 0.32, 8, 0.25, kicker.upper(), 12, color=CYAN, bold=True)
    n = len(prs.slides)
    text(s, 0.6, 7.08, 7, 0.22, "K-MEANS CLUSTERING  •  MAKAUT B.Tech CSE, Semester 7", 10, color=GREY)
    text(s, 11.73, 7.08, 1.0, 0.22, f"{n:02d} / 13", 10, color=GREY, align=PP_ALIGN.RIGHT)
    return s


# ======================================================================= plots
class Plot:
    def __init__(self, s, x, y, w, h, xlim, ylim, title=None, xlabel=None, ylabel=None,
                 ticks=None, grid=1.0):
        self.s, self.xlim, self.ylim = s, xlim, ylim
        card(s, x, y, w, h)
        top = 0.45 if title else 0.18
        left = 0.5 if (ylabel or ticks) else 0.18
        bottom = 0.5 if (xlabel or ticks) else 0.18
        self.x0, self.y0 = x + left, y + top
        self.w, self.h = w - left - 0.2, h - top - bottom
        if title:
            text(s, x, y + 0.12, w, 0.28, title, 13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
        v = xlim[0]
        while v <= xlim[1] + 1e-9:
            line(s, self.X(v), self.y0, self.X(v), self.y0 + self.h, GRID, 0.6)
            v += grid
        v = ylim[0]
        while v <= ylim[1] + 1e-9:
            line(s, self.x0, self.Y(v), self.x0 + self.w, self.Y(v), GRID, 0.6)
            v += grid
        line(s, self.x0, self.y0 + self.h, self.x0 + self.w, self.y0 + self.h, GREY, 1.25)
        line(s, self.x0, self.y0, self.x0, self.y0 + self.h, GREY, 1.25)
        if ticks:
            for v in range(int(xlim[0]), int(xlim[1]) + 1, ticks):
                text(s, self.X(v) - 0.2, self.y0 + self.h + 0.05, 0.4, 0.2, str(v), 10, color=MUTED,
                     align=PP_ALIGN.CENTER)
            for v in range(int(ylim[0]) + ticks, int(ylim[1]) + 1, ticks):
                text(s, self.x0 - 0.36, self.Y(v) - 0.1, 0.28, 0.2, str(v), 10, color=MUTED,
                     align=PP_ALIGN.RIGHT)
        if xlabel:
            text(s, self.x0, self.y0 + self.h + (0.26 if ticks else 0.12), self.w, 0.2, xlabel, 11,
                 color=MUTED, align=PP_ALIGN.CENTER)
        if ylabel:
            t = text(s, x + 0.2 - self.h / 2, self.y0 + self.h / 2 - 0.11, self.h, 0.22, ylabel, 11,
                     color=MUTED, align=PP_ALIGN.CENTER)
            t.rotation = -90

    def X(self, v):
        return self.x0 + (v - self.xlim[0]) / (self.xlim[1] - self.xlim[0]) * self.w

    def Y(self, v):
        return self.y0 + self.h - (v - self.ylim[0]) / (self.ylim[1] - self.ylim[0]) * self.h

    def dot(self, p, color=GREY, d=0.17, outline=None):
        return shape(self.s, MSO_SHAPE.OVAL, self.X(p[0]) - d / 2, self.Y(p[1]) - d / 2, d, d,
                     color, outline, 1.0)

    def cross(self, p, color, d=0.42, ghost=False):
        return shape(self.s, MSO_SHAPE.MATH_MULTIPLY, self.X(p[0]) - d / 2, self.Y(p[1]) - d / 2, d, d,
                     None if ghost else color, color if ghost else WHITE, 1.5, dash=ghost)

    def seg(self, p, q, color, width=1.25, **kw):
        return line(self.s, self.X(p[0]), self.Y(p[1]), self.X(q[0]), self.Y(q[1]), color, width, **kw)

    def tag(self, p, content, color=WHITE, dx=0.0, dy=0.0, w=0.8, size=13, fill=None):
        x, y = self.X(p[0]) + dx - w / 2, self.Y(p[1]) + dy - 0.14
        if fill:
            return label(card(self.s, x, y, w, 0.28, fill=fill, line=color, radius=0.08), content, size, color)
        return text(self.s, x, y, w, 0.28, content, size, color=color, bold=True, align=PP_ALIGN.CENTER,
                    anchor=MSO_ANCHOR.MIDDLE)

    def move_offset(self, old, new):
        return (self.X(old[0]) - self.X(new[0]), self.Y(old[1]) - self.Y(new[1]))


# ================================================================== animations
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"


def fx(shapes, kind="fade", delay=0, dur=500, offset=None):
    """One effect spec per shape. kind: fade | path (offset = start position minus final, inches)."""
    if not isinstance(shapes, (list, tuple)):
        shapes = [shapes]
    return [dict(shape=sh, kind=kind, delay=delay, dur=dur, offset=offset) for sh in shapes]


def stagger(shapes, step=40, dur=300, start=0):
    return [e for i, sh in enumerate(shapes) for e in fx(sh, delay=start + i * step, dur=dur)]


def animate(slide, clicks, auto=None):
    """clicks: list of effect lists (one per mouse click). auto: effects that play on slide entry."""
    nid = [2]

    def i():
        nid[0] += 1
        return nid[0]

    def behaviour(e, spid, node):
        if e["kind"] == "path":
            dx = e["offset"][0] / 13.333
            dy = e["offset"][1] / 7.5
            preset = 'presetID="42" presetClass="path" presetSubtype="0" accel="50000" decel="50000"'
            move = (f'<p:animMotion origin="layout" path="M {dx:.5f} {dy:.5f} L 0 0 E" pathEditMode="relative" ptsTypes="AA">'
                    f'<p:cBhvr><p:cTn id="{i()}" dur="{e["dur"]}" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                    '<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst>'
                    '</p:cBhvr></p:animMotion>')
        else:
            preset = 'presetID="10" presetClass="entr" presetSubtype="0"'
            move = (f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{i()}" dur="{e["dur"]}"/>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
        show = (f'<p:set><p:cBhvr><p:cTn id="{i()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
                '</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
        inner = move if e["kind"] == "path" else show + move
        return preset, inner

    groups = ([("auto", auto)] if auto else []) + [("click", c) for c in clicks]
    if not groups:
        return
    pars, built = [], {}
    for mode, effects in groups:
        outer = i()
        cond = '<p:cond delay="indefinite"/>'
        if mode == "auto":
            cond += '<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
        mid = i()
        nodes = []
        for k, e in enumerate(effects):
            spid = e["shape"].shape_id
            node = ("afterEffect" if mode == "auto" else "clickEffect") if k == 0 else "withEffect"
            eid = i()
            preset, inner = behaviour(e, spid, node)
            nodes.append(f'<p:par><p:cTn id="{eid}" {preset} fill="hold" grpId="0" nodeType="{node}">'
                         f'<p:stCondLst><p:cond delay="{e["delay"]}"/></p:stCondLst><p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')
            if e["shape"]._element.tag == qn("p:sp"):
                built[spid] = True
        pars.append(f'<p:par><p:cTn id="{outer}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>'
                    f'<p:par><p:cTn id="{mid}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                    f'<p:childTnLst>{"".join(nodes)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    bld = "".join(f'<p:bldP spid="{sp}" grpId="0" animBg="1"/>' for sp in built)
    xml = (f'<p:timing xmlns:p="{P_NS}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
           '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
           + "".join(pars) +
           '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
           '</p:childTnLst></p:cTn></p:par></p:tnLst>' + (f"<p:bldLst>{bld}</p:bldLst>" if bld else "") + '</p:timing>')
    slide._element.append(etree.fromstring(xml))


def finish(s, idx, clicks=(), auto=None):
    want = NOTES[idx][2].count("(CLICK)")
    assert want == len(clicks), f"slide {idx + 1}: notes have {want} clicks, animation has {len(clicks)}"
    s.notes_slide.notes_text_frame.text = note_text(idx)
    tr = etree.fromstring(f'<p:transition xmlns:p="{P_NS}" spd="med"><p:fade/></p:transition>')
    s._element.find(qn("p:clrMapOvr")).addnext(tr)
    animate(s, list(clicks), auto)


# ======================================================================== data
def nearest(p, C):
    return int(np.argmin([math.dist(p, c) for c in C]))


def means(P, lab, k):
    return [tuple(np.mean([p for p, l in zip(P, lab) if l == j], axis=0)) for j in range(k)]


# Shared example for slides 6, 7 and 8 (so the story is continuous)
PTS = [(1.4, 6.6), (2.0, 7.9), (2.7, 7.0), (3.1, 8.3), (1.9, 6.0), (3.4, 7.4), (2.5, 8.6), (1.2, 7.5),
       (6.6, 6.9), (7.4, 8.1), (8.2, 7.2), (7.0, 7.7), (8.8, 8.0), (7.9, 6.2), (8.6, 6.6), (6.9, 8.6),
       (4.0, 2.2), (4.7, 3.2), (5.4, 1.8), (6.1, 2.9), (5.0, 1.0), (4.4, 1.4), (5.9, 1.5), (5.2, 2.6)]
INIT = [(1.0, 4.6), (9.3, 4.9), (3.0, 1.45)]
LAB = [nearest(p, INIT) for p in PTS]
NEW = means(PTS, LAB, 3)
assert LAB == [0] * 8 + [1] * 8 + [2] * 8
assert [nearest(p, NEW) for p in PTS] == LAB  # already stable after one update
SAMPLE = 4  # point P on slide 7


def blobs(seed, centres, n, sd):
    r = np.random.default_rng(seed)
    out = []
    for c in centres:
        q = r.normal(0, sd, (n, 2))
        q -= q.mean(0)
        out += [tuple(v) for v in q + c]
    return out


# ====================================================================== slides
def slide1():
    s = new_slide(bg="bg_title.png")
    layers = [picture(s, f"title_cluster_{i}.png", 0, 0, 13.333, 7.5, alt=f"Glowing data cluster {i} with centroid")
              for i in (1, 2, 3)]
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.7), Inches(1.45), Inches(7.6), Inches(2.5)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.BOTTOM
    fill_tf(tf, [[("K-MEANS", {})], [("CLUSTERING", {"color": CYAN})]], 72, bold=True, font=HEAD, line=0.9)
    t.element.getparent().append(t.element)  # keep title above the art
    tag = text(s, 0.72, 0.8, 7, 0.3, "Machine Learning  |  Unsupervised Learning", 16, color=CYAN, bold=True)
    sub = text(s, 0.72, 4.3, 6.6, 0.9, "How Machines Group Similar Data Automatically", 24, color="DCE6F8")
    mk = pill(s, 0.72, 5.75, 4.9, 0.55, "MAKAUT B.Tech CSE – Semester 7", PURPLE, 16)
    finish(s, 0, auto=fx(t, dur=1200) + fx(layers[0], delay=300, dur=1200) + fx(layers[1], delay=900, dur=1200)
           + fx(layers[2], delay=1500, dur=1200) + fx([tag, sub, mk], delay=1800, dur=900))


def slide2():
    s = new_slide("WHAT IS CLUSTERING?", "The big idea")
    text(s, 0.6, 1.5, 12.1, 0.65,
         "An unsupervised learning technique that groups similar data points together based on their characteristics.",
         17, color="DCE6F8")
    pts = blobs(11, [(2.4, 2.6), (4.6, 7.6), (7.8, 5.2)], 10, 0.75)
    kw = dict(xlabel="Attendance", ylabel="Marks")
    L = Plot(s, 0.6, 2.25, 4.85, 3.95, (0, 10), (0, 10), "BEFORE: 30 students, no groups", **kw)
    R = Plot(s, 7.88, 2.25, 4.85, 3.95, (0, 10), (0, 10), "AFTER: 3 natural groups", **kw)
    left = [L.dot(p) for p in pts]
    arr = shape(s, MSO_SHAPE.RIGHT_ARROW, 5.75, 3.55, 1.85, 0.9, ROYAL)
    a1 = text(s, 5.55, 3.05, 2.25, 0.3, "RANDOM DATA", 13, bold=True, align=PP_ALIGN.CENTER, color=MUTED)
    a2 = label(arr, "CLUSTERING", 12)
    a3 = text(s, 5.55, 4.65, 2.25, 0.3, "GROUPED DATA", 13, bold=True, align=PP_ALIGN.CENTER, color=GREEN)
    right = [R.dot(p, CL[i // 10]) for i, p in enumerate(pts)]
    chips = [pill(s, 0.6 + i * 4.12, 6.38, 3.86, 0.52, t, c, 14) for i, (t, c) in enumerate(
        [("Similar points are grouped", BLUE), ("Different groups are separated", ORANGE),
         ("No predefined labels needed", PURPLE)])]
    finish(s, 1, [stagger(left, 45), fx([a1, a2, a3], dur=600),
                  stagger(right, 35) + fx(chips, delay=1200)])


def slide3():
    s = new_slide("INTRODUCTION TO K-MEANS", "Definition")
    text(s, 0.6, 1.55, 5.4, 1.1,
         "An unsupervised Machine Learning algorithm that divides a dataset into K clusters based on the similarity of data points.",
         17, color="DCE6F8")
    groups = []
    for i, (big, desc, col) in enumerate([("K", "Number of clusters", CYAN),
                                          ("MEANS", "Averages used to calculate cluster centres", GREEN),
                                          ("CLUSTERING", "Grouping similar data points", ORANGE)]):
        y = 2.9 + i * 1.32
        c = card(s, 0.6, y, 5.4, 1.12)
        a = text(s, 0.85, y + 0.12, 4.9, 0.45, big, 24, color=col, bold=True, font=HEAD)
        b = text(s, 0.85, y + 0.65, 4.9, 0.3, desc, 15, color=WHITE)
        groups.append([c, a, b])
    P = Plot(s, 6.4, 1.55, 6.33, 5.35, (0, 10), (0, 10))
    centres = [(2.6, 6.9), (7.4, 7.0), (5.0, 2.5)]
    pts = blobs(5, centres, 12, 0.65)
    viz = []
    for j, c in enumerate(centres):
        own = pts[j * 12:(j + 1) * 12]
        rx = max(abs(p[0] - c[0]) for p in own) + 0.45
        ry = max(abs(p[1] - c[1]) for p in own) + 0.45
        viz.append(shape(s, MSO_SHAPE.OVAL, P.X(c[0] - rx), P.Y(c[1] + ry), P.X(c[0] + rx) - P.X(c[0] - rx),
                         P.Y(c[1] - ry) - P.Y(c[1] + ry), CL[j], CL[j], 1.5, alpha=0.12, dash=True))
        viz += [P.dot(p, CL[j]) for p in own]
        viz.append(P.cross(c, CL[j], 0.5))
    badge = pill(s, 6.62, 6.2, 3.5, 0.5, "K = 3  →  three clusters", CYAN, 16, fill=NAVY)
    finish(s, 2, groups_fx(groups) + [fx(viz + [badge], dur=900)])


def groups_fx(groups):
    return [fx(g) for g in groups]


def slide4():
    s = new_slide("THREE IMPORTANT CONCEPTS", "Vocabulary")
    items = [("1", "K", "The number of clusters we want to create", CYAN),
             ("2", "Cluster", "A group of similar data points", ORANGE),
             ("3", "Centroid", "The centre of a cluster: the mean of its points' coordinates", GREEN)]
    cards = []
    for i, (n, name, desc, col) in enumerate(items):
        y = 1.55 + i * 1.12
        c = card(s, 0.6, y, 5.4, 0.98)
        o = label(shape(s, MSO_SHAPE.OVAL, 0.78, y + 0.23, 0.52, 0.52, col), n, 16, NAVY, font=HEAD)
        a = text(s, 1.5, y + 0.1, 4.3, 0.34, name, 18, bold=True, font=HEAD, color=col)
        b = text(s, 1.5, y + 0.48, 4.35, 0.46, desc, 13, color="DCE6F8")
        cards.append([c, o, a, b])
    fc = card(s, 0.6, 5.0, 5.4, 1.9, line=GREEN, lw=1.5)
    f1 = formula(s, "cx", 3.3, 5.47, 4.4, 0.62)
    f2 = formula(s, "cy", 3.3, 6.2, 4.4, 0.62)
    f3 = text(s, 0.6, 6.6, 5.4, 0.22, "Average of the x values, average of the y values", 11,
              color=MUTED, align=PP_ALIGN.CENTER)

    P = Plot(s, 6.4, 1.55, 6.33, 5.35, (0, 10), (0, 10))
    centres = [(2.7, 6.7), (7.3, 6.6), (5.0, 2.6)]
    pts = blobs(21, centres, 10, 0.62)
    dots = [P.dot(p, CL[i // 10], 0.18) for i, p in enumerate(pts)]
    crosses = [P.cross(c, CL[j], 0.52) for j, c in enumerate(centres)]
    k_tag = pill(s, P.X(7.4) - 1.3, 1.75, 2.6, 0.46, "K = 3 clusters", CYAN, 15, fill=NAVY)
    ring = shape(s, MSO_SHAPE.OVAL, P.X(0.8), P.Y(8.7), P.X(4.6) - P.X(0.8), P.Y(4.7) - P.Y(8.7),
                 None, BLUE, 2, dash=True)
    cl_tag = P.tag((2.7, 9.2), "Cluster", BLUE, w=1.2, size=15, fill=NAVY)
    lead = line(s, P.X(8.6), P.Y(3.9), P.X(7.48), P.Y(6.25), GREEN, 2, arrow=True)
    ct_tag = P.tag((8.6, 3.4), "Centroid (✕)", GREEN, w=1.65, size=15, fill=NAVY)
    note = P.tag((8.0, 1.0), "Need not be a data point", MUTED, w=2.4, size=12)
    finish(s, 3, [fx([ring, cl_tag]) + fx(cards[1]),
                  fx([lead, ct_tag, note]) + fx(cards[2]) + fx(crosses, delay=200),
                  fx([fc, f1, f2, f3])])


def slide5():
    s = new_slide("THE K-MEANS ALGORITHM", "How does it work?")
    seq = ["SELECT K", "INITIALIZE", "CALCULATE", "ASSIGN", "UPDATE", "REPEAT"]
    cols = [CYAN, PURPLE, BLUE, ORANGE, GREEN, PINK]
    for i, (word, col) in enumerate(zip(seq, cols)):
        x = 0.6 + i * 2.065
        pill(s, x, 1.6, 1.775, 0.5, word, col, 14, font=HEAD)
        if i < 5:
            text(s, x + 1.775, 1.69, 0.29, 0.3, "→", 16, color=MUTED, align=PP_ALIGN.CENTER)
    steps = [("select", "Select K", "Decide how many clusters you want"),
             ("init", "Initialize centroids", "Place K starting centres"),
             ("distance", "Calculate distances", "Every point to every centroid"),
             ("assign", "Assign points", "Each joins its nearest centroid"),
             ("update", "Recalculate centroids", "Move each to the mean of its points"),
             ("repeat", "Repeat", "Until convergence: nothing significant changes")]
    groups = []
    for i, ((ic, name, desc), col) in enumerate(zip(steps, cols)):
        x = 0.6 + i * 2.065
        g = [card(s, x, 2.45, 1.82, 3.45, line=col, lw=1.5),
             text(s, x, 2.62, 1.82, 0.3, f"STEP {i + 1}", 13, color=col, bold=True, align=PP_ALIGN.CENTER),
             picture(s, f"icon_{ic}.png", x + 0.36, 3.02, 1.1, 1.1, alt=name + " icon"),
             text(s, x + 0.1, 4.25, 1.62, 0.62, name, 14, bold=True, font=HEAD, align=PP_ALIGN.CENTER),
             text(s, x + 0.12, 5.0, 1.58, 0.75, desc, 12, color=MUTED, align=PP_ALIGN.CENTER)]
        if i:
            g.append(shape(s, MSO_SHAPE.RIGHT_ARROW, x - 0.235, 3.45, 0.225, 0.26, cols[i]))
        groups.append(g)
    x3, x6 = 0.6 + 2 * 2.065 + 0.91, 0.6 + 5 * 2.065 + 0.91
    loop = [line(s, x6, 5.9, x6, 6.45, PINK, 2.5), line(s, x6, 6.45, x3, 6.45, PINK, 2.5),
            line(s, x3, 6.45, x3, 5.93, PINK, 2.5, arrow=True),
            pill(s, (x3 + x6) / 2 - 2.1, 6.23, 4.2, 0.45, "Not converged? Go back to Step 3", PINK, 13, fill=NAVY)]
    finish(s, 4, [fx(g) for g in groups] + [fx(loop, dur=800)])


def slide6():
    s = new_slide("SELECT K AND INITIALIZE CENTROIDS", "Steps 1 and 2")
    c1 = [card(s, 0.6, 1.55, 4.6, 1.75, line=CYAN),
          text(s, 0.85, 1.75, 4.1, 0.3, "STEP 1  •  Select the number of clusters", 14, color=CYAN, bold=True),
          text(s, 0.85, 2.2, 4.1, 0.8, "K = 3", 44, bold=True, font=HEAD)]
    c2 = [card(s, 0.6, 3.55, 4.6, 3.35, line=PURPLE),
          text(s, 0.85, 3.75, 4.1, 0.3, "STEP 2  •  Initialize 3 centroids", 14, color=PURPLE, bold=True),
          text(s, 0.85, 4.2, 4.1, 0.7, "Starting positions are chosen randomly or with K-Means++", 15),
          text(s, 0.85, 5.15, 4.1, 0.3, "K-Means++ (smarter start)", 15, color=GREEN, bold=True, font=HEAD),
          text(s, 0.85, 5.55, 4.15, 1.2,
               ["1.  Pick the first centre at random",
                "2.  Pick the next one, favouring points far from the chosen centres",
                "3.  Continue until there are K centres"], 13, color="DCE6F8", space=4)]
    P = Plot(s, 5.55, 1.55, 7.18, 5.35, (0, 10), (0, 10), "Data before any assignment",
             xlabel="Feature 1", ylabel="Feature 2")
    for p in PTS:
        P.dot(p)
    cents = []
    for j, c in enumerate(INIT):
        cents.append([P.cross(c, CL[j], 0.55), P.tag(c, f"C{j + 1}", CL[j], dy=0.42, size=16)])
    finish(s, 5, [fx(c1), fx(c2) + [e for j, g in enumerate(cents) for e in fx(g, delay=300 + 500 * j)]])


def slide7():
    s = new_slide("CALCULATE DISTANCE AND ASSIGN CLUSTERS", "Steps 3 and 4")
    P = Plot(s, 0.6, 1.55, 7.5, 5.35, (0, 10), (0, 10), xlabel="Feature 1", ylabel="Feature 2")
    links = [P.seg(p, INIT[LAB[i]], CL[LAB[i]], 0.75, arrow=True) for i, p in enumerate(PTS) if i != SAMPLE]
    for p in PTS:
        P.dot(p)
    p = PTS[SAMPLE]
    d = [math.dist(p, c) for c in INIT]
    best = int(np.argmin(d))
    dlines, dtags = [], []
    spots = [0.55, 0.62, 0.5]
    for j, c in enumerate(INIT):
        dlines.append(P.seg(p, c, CL[j], 2.25, dash=True))
        t = spots[j]
        m = (p[0] + (c[0] - p[0]) * t, p[1] + (c[1] - p[1]) * t)
        dtags.append(P.tag(m, f"{d[j]:.2f}", CL[j], dx=-0.5 if j == 0 else 0.0, w=0.68, size=12, fill=NAVY))
    join = P.seg(p, INIT[best], GREEN, 4.5, arrow=True)
    colored = [P.dot(q, CL[LAB[i]]) for i, q in enumerate(PTS) if i != SAMPLE]
    halo = shape(s, MSO_SHAPE.OVAL, P.X(p[0]) - 0.19, P.Y(p[1]) - 0.19, 0.38, 0.38, None, WHITE, 2)
    pdot = P.dot(p, WHITE, 0.2)
    pcol = P.dot(p, CL[best], 0.22, outline=WHITE)
    ptag = P.tag(p, "P", WHITE, dx=-0.33, w=0.3, size=16)
    for j, c in enumerate(INIT):
        P.cross(c, CL[j], 0.55)
        P.tag(c, f"C{j + 1}", CL[j], dy=0.42, size=16)

    card(s, 8.45, 1.55, 4.28, 1.75, line=CYAN)
    text(s, 8.65, 1.72, 3.9, 0.3, "Euclidean distance", 14, color=CYAN, bold=True)
    formula(s, "euclid", 10.59, 2.6, 3.85, 0.75)
    head = [text(s, 8.65, 3.55, 3.9, 0.3, f"Point P = ({p[0]:g}, {p[1]:g})", 15, bold=True, font=HEAD)]
    rows = []
    for j in range(3):
        y = 3.97 + j * 0.5
        rows += [card(s, 8.45, y, 4.28, 0.42, line=GREEN if j == best else EDGE, lw=2 if j == best else 1),
                 text(s, 8.65, y + 0.08, 2.2, 0.27, f"Distance to C{j + 1}", 14, color=CL[j], bold=True),
                 text(s, 11.0, y + 0.08, 1.55, 0.27, f"{d[j]:.2f}" + ("  ✓ min" if j == best else ""), 14,
                      bold=True, align=PP_ALIGN.RIGHT)]
    rule = label(card(s, 8.45, 5.7, 4.28, 1.2, fill="0F3B33", line=GREEN, lw=2),
                 "NEAREST CENTROID\n= DATA POINT'S CLUSTER", 17, font=HEAD)
    finish(s, 6, [fx(dlines + dtags + head + [r for k, r in enumerate(rows) if k % 3 != 0 or True]),
                  fx([join, pcol, rule], dur=800),
                  stagger(colored, 40) + fx(links, delay=900, dur=700)])


def slide8():
    s = new_slide("UPDATE CENTROIDS AND REPEAT", "Step 5 and iteration")
    kw = dict(xlim=(0, 10), ylim=(0, 10))
    A = Plot(s, 0.6, 1.5, 5.45, 3.7, title="BEFORE: initial centroids", **kw)
    B = Plot(s, 7.28, 1.5, 5.45, 3.7, title="AFTER: new centroids = mean of each cluster", **kw)
    for P, cents in ((A, INIT), (B, None)):
        for i, p in enumerate(PTS):
            P.dot(p, CL[LAB[i]], 0.14)
    for j, c in enumerate(INIT):
        A.cross(c, CL[j], 0.46)
        A.tag(c, f"C{j + 1}", CL[j], dy=0.36)
    big = shape(s, MSO_SHAPE.RIGHT_ARROW, 6.24, 3.0, 0.86, 0.62, GREEN)
    ghosts, moves, newc, tags = [], [], [], []
    for j, (o, n) in enumerate(zip(INIT, NEW)):
        ghosts.append(B.cross(o, CL[j], 0.4, ghost=True))
        moves.append(B.seg(o, n, GREEN, 2.25, arrow=True, dash=True))
    for j, (o, n) in enumerate(zip(INIT, NEW)):
        c = B.cross(n, CL[j], 0.46)
        newc.append((c, B.move_offset(o, n)))
        dx, dy = [(0.78, 0.0), (-0.78, 0.0), (0.82, 0.0)][j]
        tags.append(B.tag(n, f"({n[0]:.1f}, {n[1]:.1f})", CL[j], dx=dx, dy=dy, w=0.9, size=11, fill=NAVY))

    flow = [pill(s, 0.6, 5.42, 3.0, 0.52, "OLD CENTROID", GREY, 14, font=HEAD),
            text(s, 3.6, 5.5, 0.55, 0.35, "→", 20, color=GREEN, align=PP_ALIGN.CENTER),
            pill(s, 4.15, 5.42, 3.0, 0.52, "NEW CENTROID", GREEN, 14, font=HEAD),
            text(s, 7.15, 5.5, 0.55, 0.35, "→", 20, color=GREEN, align=PP_ALIGN.CENTER),
            pill(s, 7.7, 5.42, 3.0, 0.52, "REPEAT", PINK, 14, font=HEAD)]
    rep = [card(s, 0.6, 6.1, 6.0, 0.82),
           text(s, 0.82, 6.19, 5.65, 0.66,
                ["1. Calculate distances again    2. Reassign points if necessary",
                 "3. Update centroids again"], 13, color="DCE6F8", space=3)]
    stop = [card(s, 6.8, 6.1, 5.93, 0.82, line=ORANGE, lw=1.5),
            text(s, 7.02, 6.19, 5.55, 0.66,
                 [[("STOP ", {"color": ORANGE, "bold": True}),
                   ("when assignments or centroids stop changing significantly, or another stopping condition is met", {})]],
                 13)]
    move_fx = fx([big]) + fx(ghosts) + fx(moves, delay=200)
    for c, off in newc:
        move_fx += fx(c, "path", delay=600, dur=1800, offset=off)
    for c, _ in newc:
        move_fx += fx(c, delay=300, dur=200)
    move_fx += fx(tags, delay=2400)
    finish(s, 7, [move_fx, fx(flow + rep), fx(stop)])


def slide9():
    s = new_slide("UNDERSTANDING EUCLIDEAN DISTANCE", "The mathematics")
    text(s, 0.6, 1.48, 12, 0.35, "Euclidean distance measures the straight-line distance between two points.",
         17, color="DCE6F8")
    # plot area is 4.9" x 4.2" for 7 x 6 units -> equal 0.7" per unit on both axes
    P = Plot(s, 0.6, 2.0, 5.6, 4.93, (0, 7), (2, 8), ticks=1)
    assert abs(P.w / 7 - P.h / 6) < 0.02, (P.w, P.h)
    A, B, C = (2, 3), (5, 7), (5, 3)
    tri = P.seg(A, B, CYAN, 3.5)
    dx = P.seg(A, C, ORANGE, 3, dash=True)
    dy = P.seg(C, B, PURPLE, 3, dash=True)
    sq = shape(s, MSO_SHAPE.RECTANGLE, P.X(5) - 0.2, P.Y(3) - 0.2, 0.2, 0.2, None, WHITE, 1.25)
    dxt = P.tag((3.5, 3), "Δx = 5 − 2 = 3", ORANGE, dy=0.27, w=1.7, size=14)
    dyt = P.tag((5, 5), "Δy = 7 − 3 = 4", PURPLE, dx=0.72, w=1.3, size=12)
    hyp = P.tag((3.5, 5), "d = ?", CYAN, dx=-0.55, w=0.8, size=17)
    for p, name, off in ((A, "A (2, 3)", (-0.55, 0.2)), (B, "B (5, 7)", (0.0, -0.3))):
        P.dot(p, GREEN, 0.24, outline=WHITE)
        P.tag(p, name, WHITE, dx=off[0], dy=off[1], w=1.0, size=15)

    card(s, 6.5, 2.0, 6.23, 4.93)
    formula(s, "euclid_ab", 9.6, 2.55, 5.2, 0.62)
    line(s, 6.8, 3.05, 12.43, 3.05, EDGE, 1.25)
    steps = []
    for i, (name, why) in enumerate([("s1", "Substitute"), ("s2", "Subtract"), ("s3", "Square"),
                                     ("s4", "Add")]):
        y = 3.5 + i * 0.64
        steps.append([text(s, 6.85, y - 0.11, 1.4, 0.25, why, 13, color=MUTED),
                      formula(s, name, 8.35, y, 3.9, 0.46, align="left")])
    ans = [label(card(s, 6.85, 6.02, 5.53, 0.72, fill="0F3B33", line=GREEN, lw=2),
                 "FINAL ANSWER:  d = 5", 24, font=HEAD)]
    finish(s, 8, [fx([dx, dxt]), fx([dy, dyt, sq]), fx(steps[0]), fx(steps[1]), fx(steps[2]),
                  fx(steps[3]), fx(ans)])


def slide10():
    s = new_slide("SOLVING K-MEANS STEP BY STEP", "Complete numerical example  •  K = 2")
    pts = {"A": (1, 1), "B": (2, 1), "C": (8, 8), "D": (9, 8)}
    init = [pts["A"], pts["C"]]
    lab = {k: nearest(v, init) for k, v in pts.items()}
    new = means(list(pts.values()), list(lab.values()), 2)
    assert new == [(1.5, 1.0), (8.5, 8.0)]
    assert all(nearest(v, new) == lab[k] for k, v in pts.items())
    col = [BLUE, ORANGE]

    P = Plot(s, 0.6, 1.5, 5.3, 5.42, (0, 10), (0, 10), ticks=2)
    for k, p in pts.items():
        P.dot(p, GREY, 0.2)
    rings, ring_tags = [], []
    for j, c in enumerate(init):
        rings.append(shape(s, MSO_SHAPE.OVAL, P.X(c[0]) - 0.22, P.Y(c[1]) - 0.22, 0.44, 0.44, None, col[j], 2.5,
                           dash=True))
    ring_tags = [P.tag(init[0], "initial C1", col[0], dy=-0.8, w=1.0, size=11),
                 P.tag(init[1], "initial C2", col[1], dy=-0.8, w=1.0, size=11)]
    colored = [P.dot(p, col[lab[k]], 0.22) for k, p in pts.items()]
    for k, p in pts.items():
        dx = -0.22 if k in "AC" else 0.22
        P.tag(p, k, WHITE, dx=dx, dy=0.3, w=0.3, size=15)
    regions = [shape(s, MSO_SHAPE.OVAL, P.X(c[0]) - 0.75, P.Y(c[1]) - 0.62, 1.5, 1.24, col[j], col[j], 1.25,
                     alpha=0.14, dash=True) for j, c in enumerate(new)]
    crosses = [P.cross(c, col[j], 0.3) for j, c in enumerate(new)]
    ntags = [P.tag(new[0], "new C1 (1.5, 1)", col[0], dx=1.45, dy=-0.25, w=1.5, size=12, fill=NAVY),
             P.tag(new[1], "new C2 (8.5, 8)", col[1], dx=-0.55, dy=0.82, w=1.5, size=12, fill=NAVY)]

    head = text(s, 6.2, 1.5, 6.5, 0.28, "① Distances from the initial centroids  C1 (1,1),  C2 (8,8)", 13,
                color=CYAN, bold=True)
    data = [("Point", "to C1", "to C2", "Cluster"),
            ("A (1,1)", "0", "√98 ≈ 9.90", "1"), ("B (2,1)", "1", "√85 ≈ 9.22", "1"),
            ("C (8,8)", "√98 ≈ 9.90", "0", "2"), ("D (9,8)", "√113 ≈ 10.63", "1", "2")]
    gf = s.shapes.add_table(5, 4, Inches(6.2), Inches(1.86), Inches(6.53), Inches(1.9))
    tbl = gf.table
    for c, w in enumerate([1.45, 1.85, 1.85, 1.38]):
        tbl.columns[c].width = Inches(w)
    for r, row in enumerate(data):
        tbl.rows[r].height = Inches(0.38)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            small = r and c in (1, 2) and val in ("0", "1")
            cell.fill.fore_color.rgb = rgb(ROYAL if r == 0 else ("12332F" if small else PANEL))
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            color = WHITE
            if r and c == 3:
                color = col[int(val) - 1]
            if small:
                color = GREEN
            fill_tf(cell.text_frame, val, 14, color=color, bold=(r == 0 or c == 3 or bool(small)),
                    align=PP_ALIGN.CENTER)
    assign = [card(s, 6.2, 3.92, 6.53, 0.5, line=EDGE),
              text(s, 6.38, 4.03, 6.2, 0.3,
                   [[("② Assign:   ", {"color": CYAN, "bold": True}), ("Cluster 1 = A, B", {"color": BLUE, "bold": True}),
                     ("        ", {}), ("Cluster 2 = C, D", {"color": ORANGE, "bold": True})]], 14)]
    upd_head = [text(s, 6.2, 4.58, 6.5, 0.28, "③ Update: new centroid = mean of the points", 13, color=CYAN, bold=True)]
    upd = []
    for j, (nm, eq, res) in enumerate([("C1", "( (1+2)/2 , (1+1)/2 )", "= (1.5, 1)"),
                                       ("C2", "( (8+9)/2 , (8+8)/2 )", "= (8.5, 8)")]):
        x = 6.2 + j * 3.32
        upd += [card(s, x, 4.93, 3.21, 0.92, line=col[j], lw=1.5),
                text(s, x, 5.02, 3.21, 0.3, f"{nm} = {eq}", 14, align=PP_ALIGN.CENTER),
                text(s, x, 5.4, 3.21, 0.34, res, 19, color=col[j], bold=True, font=HEAD, align=PP_ALIGN.CENTER)]
    conv = [card(s, 6.2, 6.0, 6.53, 0.92, fill="0F3B33", line=GREEN, lw=2),
            text(s, 6.38, 6.1, 6.2, 0.74,
                 [[("④ Next iteration: assignments unchanged → CONVERGED ✓", {"bold": True, "size": 15})],
                  [("A, B are 0.5 from new C1 and C, D are 0.5 from new C2", {"color": "BFEBD9", "size": 12})]],
                 14, space=4)]
    move = fx(upd_head + upd) + fx(rings + ring_tags, dur=200)
    for j, c in enumerate(crosses):
        off = P.move_offset(init[j], new[j])
        move += fx(c, delay=300, dur=200) + fx(c, "path", delay=500, dur=1500, offset=off)
    move += fx(ntags, delay=2000)
    finish(s, 9, [fx([head, gf] + rings + ring_tags), fx(assign + colored + regions, dur=800), move, fx(conv)])


def slide11():
    s = new_slide("HOW DOES K-MEANS FIND GOOD CLUSTERS?", "Objective function and Elbow Method")
    card(s, 0.6, 1.55, 5.7, 5.35)
    text(s, 0.85, 1.75, 5.2, 0.3, "A.  OBJECTIVE FUNCTION", 15, color=CYAN, bold=True, font=HEAD)
    text(s, 0.85, 2.18, 5.2, 0.55, "Minimise the Within-Cluster Sum of Squares (WCSS)", 14, color="DCE6F8")
    obj = [formula(s, "J", 3.45, 3.3, 4.9, 1.1)]
    for i, (sym, meaning) in enumerate([("K", "Number of clusters"), ("Cⱼ", "Cluster j"),
                                        ("x", "A data point"), ("μⱼ", "Centroid of cluster j")]):
        y = 4.1 + i * 0.4
        obj += [text(s, 1.1, y, 0.6, 0.3, sym, 17, color=GREEN, bold=True),
                text(s, 1.85, y + 0.02, 4.0, 0.3, meaning, 14)]
    obj.append(label(card(s, 0.85, 5.82, 5.2, 0.9, fill="0F3B33", line=GREEN, lw=1.5),
                     "Keep data points as close as possible to their own cluster centroid", 14, margin=0.15))

    card(s, 6.55, 1.55, 6.18, 5.35)
    head = text(s, 6.8, 1.75, 5.7, 0.3, "B.  ELBOW METHOD", 15, color=ORANGE, bold=True, font=HEAD)
    cd = CategoryChartData()
    cd.categories = ["1", "2", "3", "4", "5"]
    cd.add_series("WCSS", (1000, 500, 200, 170, 150))
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(6.7), Inches(2.1), Inches(5.9), Inches(3.3), cd)
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.size, ch.font.name = Pt(12), BODY
    ch.font.color.rgb = rgb(MUTED)
    for ax, title in ((ch.category_axis, "Number of clusters (K)"), (ch.value_axis, "WCSS")):
        ax.has_title = True
        ax.axis_title.text_frame.text = title
        style_run(ax.axis_title.text_frame.paragraphs[0].runs[0], 12, MUTED)
        ax.format.line.color.rgb = rgb(GREY)
    va = ch.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 0, 1200, 300
    va.major_gridlines.format.line.color.rgb = rgb(EDGE)
    va.tick_labels.number_format = "0"
    va.tick_labels.number_format_is_linked = False
    plot = ch.plots[0]
    ser = plot.series[0]
    ser.smooth = False
    ser.format.line.color.rgb = rgb(CYAN)
    ser.format.line.width = Pt(3)
    ser.marker.style, ser.marker.size = XL_MARKER_STYLE.CIRCLE, 9
    ser.marker.format.fill.solid()
    ser.marker.format.fill.fore_color.rgb = rgb(CYAN)
    for i, v in enumerate((1000, 500, 200, 170, 150)):
        dl = ser.points[i].data_label
        dl.has_text_frame = False
        dl.show_value = True
        dl.position = XL_LABEL_POSITION.ABOVE
        dl.font.size, dl.font.bold = Pt(12), True
        dl.font.color.rgb = rgb(ORANGE if i == 2 else WHITE)
    m = ser.points[2].marker
    m.style, m.size = XL_MARKER_STYLE.CIRCLE, 18
    m.format.fill.solid()
    m.format.fill.fore_color.rgb = rgb(ORANGE)
    m.format.line.color.rgb = rgb(WHITE)
    elbow = [pill(s, 9.9, 2.55, 2.6, 0.48, "Elbow at K = 3", ORANGE, 15, fill=NAVY),
             line(s, 10.75, 3.03, 10.22, 4.02, ORANGE, 2, arrow=True)]
    stp = text(s, 6.85, 5.5, 5.7, 1.0,
               ["1. Run K-Means for different K values    2. Calculate WCSS",
                "3. Plot K against WCSS    4. Find the elbow point",
                "5. Select a reasonable K near that point"], 13, color="DCE6F8", space=4)
    warn = text(s, 6.85, 6.52, 5.7, 0.25, "Illustrative values only, not a universal answer.", 12,
                color=ORANGE, bold=True)
    finish(s, 10, [fx(obj), fx([head, gf, stp, warn], dur=900), fx(elbow)])


def slide12():
    s = new_slide("K-MEANS IN THE REAL WORLD", "Advantages, disadvantages and applications")

    def plist(y, h, title, col, mark, items):
        card(s, 0.6, y, 4.55, h, line=col, lw=1.5)
        text(s, 0.82, y + 0.14, 4.1, 0.3, title, 15, color=col, bold=True, font=HEAD)
        for i, it in enumerate(items):
            text(s, 0.82, y + 0.56 + i * 0.37, 0.25, 0.28, mark, 14, color=col, bold=True)
            text(s, 1.12, y + 0.57 + i * 0.37, 3.95, 0.28, it, 13)

    plist(1.5, 2.55, "A.  ADVANTAGES", GREEN, "✓",
          ["Simple and easy to understand", "Computationally efficient for many datasets",
           "Good for compact, well-separated clusters", "Useful for customer segmentation",
           "Can work with large datasets"])
    plist(4.3, 2.62, "B.  DISADVANTAGES", ORANGE, "✗",
          ["K must be selected beforehand", "Sensitive to initial centroid positions",
           "Sensitive to outliers", "Struggles with irregularly shaped clusters",
           "Feature scaling can be important"])
    apps = [("retail", "CUSTOMER SEGMENTATION", "Group customers by purchasing habits and spending patterns", BLUE),
            ("segmentation", "IMAGE SEGMENTATION", "Group similar pixels into image regions", CYAN),
            ("healthcare", "HEALTHCARE", "Group patients with similar characteristics for research", GREEN),
            ("geography", "GEOGRAPHICAL ANALYSIS", "Group geographical locations based on similarities", PURPLE)]
    groups = []
    for i, (img, title, desc, col) in enumerate(apps):
        x, y = 5.4 + (i % 2) * 3.73, 1.5 + (i // 2) * 2.75
        groups.append([card(s, x, y, 3.6, 2.67, line=col, lw=1.25),
                       picture(s, f"app_{img}.png", x + 0.1, y + 0.1, 3.4, 3.4 * 3 / 7, alt=title.title()),
                       text(s, x + 0.15, y + 1.66, 3.3, 0.28, title, 13, color=col, bold=True, font=HEAD),
                       text(s, x + 0.15, y + 2.02, 3.3, 0.55, desc, 12, color="DCE6F8")])
    finish(s, 11, [fx(g) for g in groups])


def slide13():
    s = new_slide("WHAT HAVE WE LEARNED?", "Final summary and exam revision")
    card(s, 0.6, 1.5, 3.95, 4.4)
    text(s, 0.8, 1.66, 3.6, 0.3, "SUMMARY", 14, color=CYAN, bold=True, font=HEAD)
    for i, t in enumerate(["K-Means is an unsupervised learning algorithm",
                           "It groups similar data points into K clusters",
                           "It uses centroids to represent cluster centres",
                           "It assigns points to the nearest centroid",
                           "It updates centroids iteratively",
                           "It tries to minimise WCSS"]):
        y = 2.12 + i * 0.61
        label(shape(s, MSO_SHAPE.OVAL, 0.8, y + 0.04, 0.34, 0.34, ROYAL), str(i + 1), 12, margin=0)
        text(s, 1.27, y, 3.15, 0.48, t, 13)
    card(s, 4.72, 1.5, 3.95, 4.4, line=GREEN)
    text(s, 4.92, 1.66, 3.6, 0.3, "IMPORTANT FORMULAS", 14, color=GREEN, bold=True, font=HEAD)
    for y, name, fname, h in [(2.12, "Euclidean distance", "euclid", 0.62),
                              (3.3, "Centroid", "mu", 0.8),
                              (4.67, "Objective function", "J", 0.82)]:
        text(s, 4.92, y, 3.6, 0.25, name, 12, color=MUTED, bold=True)
        formula(s, fname, 6.69, y + 0.3 + h / 2, 3.6, h)
    card(s, 8.84, 1.5, 3.89, 4.4, line=ORANGE)
    text(s, 9.04, 1.66, 3.5, 0.3, "IMPORTANT MAKAUT QUESTIONS", 13, color=ORANGE, bold=True, font=HEAD)
    text(s, 9.04, 2.12, 3.55, 3.7,
         ["1.  Explain the K-Means clustering algorithm with an example.",
          "2.  Explain the working steps of K-Means.",
          "3.  Calculate Euclidean Distance between two points.",
          "4.  Calculate the centroid of a cluster.",
          "5.  Explain the Elbow Method.",
          "6.  Discuss advantages and disadvantages of K-Means."], 13, space=8)
    quote = label(card(s, 0.6, 6.05, 8.07, 0.87, line=PURPLE, lw=1.5),
                  "“From thousands of scattered data points to meaningful groups – this is the power of K-Means Clustering.”",
                  15, margin=0.2)
    thanks = label(card(s, 8.84, 6.05, 3.89, 0.87, fill=ROYAL, line=CYAN, lw=1.5),
                   "THANK YOU FOR WATCHING!", 16, font=HEAD)
    finish(s, 12, auto=fx(quote, delay=600, dur=900) + fx(thanks, delay=1600, dur=900))


if __name__ == "__main__":
    set_theme()
    for fn in (slide1, slide2, slide3, slide4, slide5, slide6, slide7, slide8, slide9, slide10,
               slide11, slide12, slide13):
        fn()
    assert len(prs.slides) == 13
    prs.core_properties.title = "K-Means Clustering Algorithm"
    prs.core_properties.subject = "Understanding Unsupervised Machine Learning Through Visual Examples"
    prs.core_properties.author = "K-Means lecture"
    prs.save(OUT)
    total, words = write_txt(ROOT / "speaker_notes.txt")
    print(f"Saved {OUT.name}: {len(prs.slides)} slides, narration {words} words, {total // 60}:{total % 60:02d}")
