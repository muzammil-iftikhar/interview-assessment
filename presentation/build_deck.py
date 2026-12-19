#!/usr/bin/env python3
"""Build the visually designed interview deck with python-pptx."""
import struct
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT = "Systems_Limited_SA_Agentic_Delivery.pptx"
IMG = "img/"

def rgb(h):
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

DARK = rgb("0C1F2A")
DARK2 = rgb("12303D")
DARK3 = rgb("173D4A")
LIGHT = rgb("F4F7F8")
WHITE = rgb("FFFFFF")
INK = rgb("0C1F2A")
MUTED = rgb("5B6E78")
TEAL = rgb("0E8F84")
TEAL_DARK = rgb("0B6E63")
MINT = rgb("6EE0CB")
AMBER = rgb("F2A93B")
AMBER_BG = rgb("FCEDD2")
AMBER_TXT = rgb("8A5A0A")
CORAL = rgb("FF6B5C")
CORAL_BG = rgb("FFE7E4")
CORAL_TXT = rgb("A52E22")
SOFT = rgb("EDF2F6")
BORDER = rgb("D7E2E4")
PALE_TEAL = rgb("E5F2EF")
DARK_MUTED = rgb("A9C1C7")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def box(slide, x, y, w, h, fill, line=None, radius=0.08, kind=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh


def circle(slide, x, y, d, fill, line=None, text=None, text_color=WHITE, size=13, bold=True, font="Calibri"):
    sh = box(slide, x, y, d, d, fill, line=line, kind=MSO_SHAPE.OVAL)
    if text:
        tf = sh.text_frame
        tf.clear()
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = text
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = text_color
    return sh


def text(slide, x, y, w, h, blocks, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for b in blocks:
        lines = str(b.get("text", "")).split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.alignment = b.get("align", align)
            p.line_spacing = b.get("line_spacing", 1.02)
            p.space_before = Pt(b.get("space_before", 0) if i == 0 else 0)
            p.space_after = Pt(b.get("space_after", 0) if i == len(lines) - 1 else 0)
            r = p.add_run()
            r.text = line
            f = r.font
            f.name = b.get("font", "Calibri")
            f.size = Pt(b.get("size", 14))
            f.bold = b.get("bold", False)
            f.italic = b.get("italic", False)
            f.color.rgb = b.get("color", INK)
    return tb


def png_size(path):
    with open(path, "rb") as f:
        f.read(16)
        w, h = struct.unpack(">II", f.read(8))
        return w, h


def image_fit(slide, path, x, y, w, h, frame=False):
    iw, ih = png_size(path)
    s = min(w / iw, h / ih)
    pw, ph = iw * s, ih * s
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    if frame:
        p = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
        p.line.color.rgb = BORDER
        p.line.width = Pt(0.75)
        return p
    return slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))


def note(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def footer(slide, idx, dark=False):
    c = rgb("6F8A93") if dark else MUTED
    text(slide, 0.7, 7.12, 8.0, 0.25, [{"text": "Muzammil Iftikhar  ·  Systems Limited  ·  21 December 2026", "size": 9, "color": c}])
    text(slide, 11.8, 7.12, 0.85, 0.25, [{"text": f"{idx:02d} / 11", "size": 9, "color": c, "align": PP_ALIGN.RIGHT}], align=PP_ALIGN.RIGHT)


def header(slide, kicker, title, subtitle=None):
    text(slide, 0.7, 0.42, 10.0, 0.28, [{"text": kicker, "size": 11, "bold": True, "color": TEAL_DARK}])
    text(slide, 0.7, 0.72, 11.9, 0.65, [{"text": title, "size": 34, "bold": True, "font": "Cambria", "color": INK}])
    if subtitle:
        text(slide, 0.7, 1.34, 11.9, 0.35, [{"text": subtitle, "size": 15, "color": MUTED}])


# ---------------- Slide 1 — Cover ----------------
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
# soft geometric motif: large ring + overlapping dark panel on the right
ring = box(s, 8.25, 0.55, 5.8, 5.8, DARK, kind=MSO_SHAPE.OVAL)
ring.fill.background()
ring.line.color.rgb = DARK3
ring.line.width = Pt(1.25)
# right pillar card
box(s, 8.45, 1.30, 4.2, 4.95, DARK2, radius=0.075)
text(s, 8.78, 1.58, 3.6, 0.25, [{"text": "WHAT THIS DEMO SHOWS", "size": 10.5, "bold": True, "color": MINT}])
pillars = [
    ("01", "Architecture", "A simple, portable core: React SPA, FastAPI, PostgreSQL, Docker."),
    ("02", "Agentic delivery", "Skills, subagents and worktrees, visible on one live board."),
    ("03", "Judge gate", "Security and correctness reviewed before a human merges."),
]
py = 2.05
for num, h1, body in pillars:
    box(s, 8.78, py, 0.5, 0.5, DARK3, kind=MSO_SHAPE.OVAL)
    text(s, 8.78, py + 0.115, 0.5, 0.25, [{"text": num, "size": 11.5, "bold": True, "color": MINT, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
    text(s, 9.45, py - 0.02, 2.9, 0.3, [{"text": h1, "size": 16.5, "bold": True, "color": WHITE}])
    text(s, 9.45, py + 0.30, 2.9, 0.75, [{"text": body, "size": 12.5, "color": DARK_MUTED, "line_spacing": 1.06}])
    py += 1.32
# left copy
text(s, 0.8, 1.22, 7.2, 0.3, [{"text": "SOLUTIONS ARCHITECT INTERVIEW", "size": 12, "bold": True, "color": MINT}])
text(s, 0.8, 1.66, 7.1, 1.9, [{"text": "Agentic\nApplication Delivery", "size": 48, "bold": True, "font": "Cambria", "color": WHITE, "line_spacing": 0.95}])
text(s, 0.8, 3.72, 6.7, 1.05, [{"text": "A deliberately simple app, a real agentic workflow — and a judge gate to trust it.", "size": 20, "color": rgb("C7D6DA"), "line_spacing": 1.1}])
box(s, 0.82, 5.42, 0.16, 0.16, AMBER, kind=MSO_SHAPE.OVAL)
text(s, 1.12, 5.32, 6.0, 0.35, [{"text": "Muzammil Iftikhar", "size": 18, "bold": True, "color": WHITE}])
text(s, 1.12, 5.72, 6.0, 0.3, [{"text": "Systems Limited  ·  Monday, 21 December 2026", "size": 13, "color": DARK_MUTED}])
note(s, "0:00-0:20  Open: 'For the prepared exercise I used a small open-source full-stack starter as a vehicle to demonstrate an end-to-end agentic engineering workflow and the architecture around it.' Three things to show: a simple portable architecture, an agentic delivery workflow, and a judge gate that earns trust before merge.")

# ---------------- Slide 2 — What the app is ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
text(s, 0.7, 0.42, 10.0, 0.28, [{"text": "THE VEHICLE", "size": 11, "bold": True, "color": TEAL_DARK}])
text(s, 0.7, 0.72, 11.9, 0.6, [{"text": "A deliberately simple app", "size": 34, "bold": True, "font": "Cambria", "color": INK}])
text(s, 0.7, 1.35, 11.5, 0.35, [{"text": "Multi-user item / task tracker — built from a small open-source full-stack starter.", "size": 15, "color": MUTED}])
rows = [
    ("1", "What it does", "Login, create / edit / delete items with a title, description and tags; filter items by tag.", TEAL),
    ("2", "The stack", "React SPA → FastAPI API → PostgreSQL 18 — one Docker Compose stack, running locally.", TEAL),
    ("3", "Why this app", "Intentionally small: a real codebase to demonstrate the agentic lifecycle, not product complexity.", AMBER),
]
ry = 1.95
for num, h1, body, col in rows:
    circle(s, 0.74, ry + 0.04, 0.48, PALE_TEAL if col == TEAL else AMBER_BG, text=num, text_color=TEAL_DARK if col == TEAL else AMBER_TXT, size=14)
    text(s, 1.42, ry, 5.9, 0.32, [{"text": h1, "size": 16.5, "bold": True, "color": INK}])
    text(s, 1.42, ry + 0.34, 5.9, 0.62, [{"text": body, "size": 13.5, "color": MUTED, "line_spacing": 1.08}])
    ry += 1.20
box(s, 0.7, 5.78, 6.95, 0.78, PALE_TEAL, radius=0.12)
text(s, 0.96, 5.97, 6.45, 0.4, [{"text": "Same workflow maps directly to enterprise workloads.", "size": 14.5, "bold": True, "color": TEAL_DARK}])
box(s, 8.02, 1.36, 4.6, 5.55, WHITE, line=BORDER, radius=0.05)
# stylised sandbox product view (light, clean)
box(s, 8.22, 1.58, 4.2, 0.46, SOFT, radius=0.25)
circle(s, 8.38, 1.72, 0.16, CORAL)
circle(s, 8.62, 1.72, 0.16, AMBER)
circle(s, 8.86, 1.72, 0.16, MINT)
text(s, 9.05, 1.72, 3.2, 0.2, [{"text": "localhost:8000/items", "size": 9.5, "color": MUTED, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
text(s, 8.30, 2.20, 2.8, 0.32, [{"text": "Items", "size": 19, "bold": True, "font": "Cambria", "color": INK}])
box(s, 11.48, 2.22, 0.94, 0.30, TEAL, radius=0.5)
text(s, 11.48, 2.27, 0.94, 0.2, [{"text": "+ Add", "size": 9.5, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
text(s, 8.30, 2.55, 3.4, 0.2, [{"text": "Create and manage your items", "size": 9.5, "color": MUTED}])
box(s, 8.22, 2.88, 4.2, 0.42, PALE_TEAL, radius=0.2)
text(s, 8.42, 2.98, 3.6, 0.22, [{"text": "Filter by tag:  demo", "size": 10.5, "color": TEAL_DARK}])
def mock_item(y, title, desc, tags):
    box(s, 8.22, y, 4.2, 0.78, WHITE, line=BORDER, radius=0.08)
    text(s, 8.40, y + 0.10, 3.0, 0.2, [{"text": title, "size": 11, "bold": True, "color": INK}])
    text(s, 8.40, y + 0.32, 3.1, 0.2, [{"text": desc, "size": 8.8, "color": MUTED}])
    tx = 8.40
    for tg in tags:
        tw = 0.20 + 0.075 * len(tg)
        box(s, tx, y + 0.52, tw, 0.18, PALE_TEAL, radius=0.5)
        text(s, tx, y + 0.545, tw, 0.14, [{"text": tg, "size": 7.5, "color": TEAL_DARK, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
        tx += tw + 0.08
mock_item(3.46, "Interview demo item", "Seeded record for the walkthrough", ["demo", "fastapi"])
mock_item(4.36, "Prepare for Systems Limited", "Review deck and architecture", ["interview", "prep"])
mock_item(5.26, "Publish API docs", "Confirm OpenAPI reference", ["docs"])
text(s, 8.15, 6.30, 4.35, 0.3, [{"text": "Product view — items, tags and tag filter", "size": 11, "color": MUTED, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
footer(s, 2)
note(s, "0:20-0:50  Say: 'It is a multi-user item or task tracker: login, create/edit/delete items with title, description and tags, and filter by tag. React, FastAPI, PostgreSQL, running in Docker.' Then make the purpose explicit: 'The app is intentionally simple; it is a vehicle to demonstrate the agentic delivery lifecycle and architecture reasoning in two days. The same approach maps to enterprise workloads.' Point at the live screenshot if useful.")

# ---------------- Slide 3 — Strategy ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "OPERATING MODEL", "How the work was structured", "The agent is part of the workflow — not a chat box used for snippets.")
cards = [
    ("1", "Context", "AGENTS.md, feature spec and ADR, skills and board cards give the agent constraints, standards and scope."),
    ("2", "Plan", "Spec first. Work is broken into visible cards with acceptance criteria on the live board."),
    ("3", "Parallel build", "scout → researcher → worker subagents across three git worktrees: backend, frontend, ops / CI."),
    ("4", "Judge & merge", "CI plus a read-only judge gate validate the change; a human approves merge at the boundary."),
]
cw, gap, cx = 2.85, 0.24, 0.7
for i, (num, h1, body) in enumerate(cards):
    x = cx + i * (cw + gap)
    box(s, x, 1.88, cw, 3.35, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.25, 2.12, 0.5, PALE_TEAL, text=num, text_color=TEAL_DARK, size=14)
    text(s, x + 0.25, 2.82, cw - 0.5, 0.38, [{"text": h1, "size": 17, "bold": True, "color": INK}])
    text(s, x + 0.25, 3.28, cw - 0.5, 1.65, [{"text": body, "size": 13, "color": MUTED, "line_spacing": 1.1}])
stages = ["Backlog", "In Progress", "Review", "Judge Running", "Changes Requested", "Done"]
pw, pgap = 1.86, 0.12
px = 0.78
for i, st in enumerate(stages):
    fill = WHITE
    col = INK
    line = BORDER
    if st == "Judge Running":
        fill, col, line = AMBER_BG, AMBER_TXT, AMBER_BG
    if st == "Changes Requested":
        fill, col, line = CORAL_BG, CORAL_TXT, CORAL_BG
    pill = box(s, px + i * (pw + pgap), 5.52, pw, 0.46, fill, line=line, radius=0.5)
    text(s, px + i * (pw + pgap), 5.62, pw, 0.25, [{"text": st, "size": 10.8, "bold": True, "color": col, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
text(s, 0.7, 6.30, 11.9, 0.35, [{"text": "Automation inside the sandbox   ·   human approval at merge and outside the sandbox", "size": 14, "bold": True, "color": INK}])
footer(s, 3)
note(s, "0:50-1:50  Walk the operating model: context is supplied deliberately (AGENTS.md, spec/ADR, installed skills, board cards); three parallel worktree tasks ran with scout/researcher/worker subagents; the Backlog.md board kept every stage visible; automation was allowed inside the sandbox while human approval stayed at merge and outside the sandbox. This maps directly to plan → design → build → test → deploy → maintain.")

# ---------------- Slide 4 — Architecture image ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
s.shapes.add_picture(IMG + "architecture.png", 0, 0, width=prs.slide_width, height=prs.slide_height)
note(s, "1:50-2:20  Point top-to-bottom: (1) the agent workbench — orchestrator, subagents/worktrees, live kanban, MCP servers; (2) the quality gate — PR, CI, read-only judge using the Cloudflare security-audit skill, ACCEPT/REJECT, human merge and post-merge revert path; (3) runtime — browser → Traefik → FastAPI container serving the API and built React SPA → PostgreSQL 18. Emphasise it is deliberately local Docker so the demo has no cloud dependency and is reproducible.")

# ---------------- Slide 5 — Workflow in motion ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "AGENTIC LIFECYCLE", "Workflow in motion", "Context → plan → build → validate → judge → deploy → maintain.")
points = [
    ("3", "Three tasks in parallel", "Backend · Frontend · Ops in separate worktrees, one board."),
    ("M", "MCP servers in use", "GitHub · Context7 · chrome-devtools."),
    ("CI", "Validation is automated", "73 tests · 93% · 4 e2e shards · Compose build."),
    ("1", "Visible on one board", "Stages, owners and verdicts tracked live."),
]
pcw, pgap = 2.86, 0.16
for i, (badge, h1, body) in enumerate(points):
    x = 0.70 + i * (pcw + pgap)
    box(s, x, 1.78, pcw, 1.50, WHITE, line=BORDER, radius=0.08)
    circle(s, x + 0.20, 1.98, 0.38, PALE_TEAL, text=badge, text_color=TEAL_DARK, size=10 if len(badge) > 1 else 12.5)
    text(s, x + 0.68, 1.94, pcw - 0.82, 0.3, [{"text": h1, "size": 14, "bold": True, "color": INK}])
    text(s, x + 0.68, 2.27, pcw - 0.82, 0.88, [{"text": body, "size": 11.3, "color": MUTED, "line_spacing": 1.05}])
cols = [
    ("Backlog", [("IA-15  Rehearsal +\nPart 2 drill", False)], None),
    ("In Progress", [("IA-14  Deck, diagram,\nbackup recording", False)], None),
    ("Review", [("PR #1  Tags +\njudge gate", False)], None),
    ("Judge Running", [("security-audit +\nedge-case review", False)], AMBER_BG),
    ("Changes Requested", [("seeded issue\n→ fixed", False)], CORAL_BG),
    ("Done", [("IA-9  Judge REJECT", True), ("IA-11  Judge ACCEPT", True), ("IA-13  Local deploy", True)], None),
]
cbw, cbgap = 1.87, 0.11
for i, (name, cards, tint) in enumerate(cols):
    x = 0.70 + i * (cbw + cbgap)
    box(s, x, 3.55, cbw, 2.72, tint if tint else SOFT, radius=0.08)
    dotcol = AMBER if name == "Judge Running" else CORAL if name == "Changes Requested" else TEAL
    circle(s, x + 0.15, 3.70, 0.10, dotcol)
    text(s, x + 0.32, 3.63, cbw - 0.40, 0.25, [{"text": name, "size": 9.6, "bold": True, "color": INK}])
    cy = 3.98
    for card, compact in cards:
        ch = 0.38 if compact else 0.62
        box(s, x + 0.10, cy, cbw - 0.20, ch, WHITE, line=BORDER, radius=0.12)
        text(s, x + 0.19, cy + (0.09 if compact else 0.10), cbw - 0.36, ch - 0.12, [{"text": card, "size": 8.1, "bold": compact, "color": INK, "line_spacing": 1.0}])
        cy += ch + 0.11
text(s, 0.70, 6.44, 11.95, 0.3, [{"text": "Backlog.md live board — 6 stages at localhost:6420  ·  15 cards: 13 done, 2 in flight", "size": 11.5, "color": MUTED}])
footer(s, 5)
note(s, "2:20-3:40  Show the board (live at 127.0.0.1:6420): three parallel tasks ran in their own worktrees — backend, frontend, ops/CI — each driven by scout → researcher → worker subagents; one consolidated board is updated from the main checkout. Mention MCP concretely: GitHub for PR/comments, Context7 for docs grounding, chrome-devtools for live browser verification. Cite validation evidence: 73 tests, 93% coverage, 4 Playwright shards, Compose build and workflow lint green. Emphasise the visible stages and that rejected cards stay in Changes Requested until fixed and re-reviewed. The board shows stage names from the live Backlog.md UI; the card summary mirrors the actual delivery cycle.")

# ---------------- Slide 6 — Judge gate (dark) ----------------
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, 0.7, 0.42, 10.0, 0.28, [{"text": "JUDGE GATE", "size": 11, "bold": True, "color": MINT}])
text(s, 0.7, 0.72, 11.0, 0.6, [{"text": "Review at agent speed", "size": 34, "bold": True, "font": "Cambria", "color": WHITE}])
text(s, 0.7, 1.34, 11.0, 0.35, [{"text": "A read-only judge reviews every PR — security plus edge cases — before merge.", "size": 15, "color": DARK_MUTED}])
left = [
    ("1", "Read-only by design", "Cloudflare security-audit skill + edge-case / correctness review; no write access, no side effects."),
    ("2", "Thresholded for signal", "Only Critical / Major issues block merge. Medium and Low findings become advisory follow-ups."),
    ("3", "Human at the boundary", "ACCEPT permits a human merge; post-merge REJECT opens an auto-revert PR and blocks deployment."),
]
ly = 1.90
for num, h1, body in left:
    circle(s, 0.72, ly + 0.02, 0.44, DARK3, text=num, text_color=MINT, size=12.5)
    text(s, 1.35, ly, 5.5, 0.32, [{"text": h1, "size": 17, "bold": True, "color": WHITE}])
    text(s, 1.35, ly + 0.35, 5.45, 0.75, [{"text": body, "size": 13.3, "color": DARK_MUTED, "line_spacing": 1.08}])
    ly += 1.38
box(s, 7.40, 1.58, 5.25, 4.95, DARK2, radius=0.06)
text(s, 7.72, 1.80, 4.6, 0.25, [{"text": "PR #1 — LIVE DEMO", "size": 10.5, "bold": True, "color": MINT}])
box(s, 7.72, 2.14, 4.60, 1.32, rgb("3A2324"), line=rgb("693D3A"), radius=0.10)
text(s, 7.95, 2.25, 2.2, 0.5, [{"text": "REJECT", "size": 25, "bold": True, "font": "Cambria", "color": CORAL}])
text(s, 7.95, 2.78, 4.15, 0.55, [{"text": "Critical issue seeded on a feature branch — never on master.", "size": 12, "color": rgb("E0C4C1"), "line_spacing": 1.05}])
text(s, 7.72, 3.56, 1.55, 0.3, [{"text": "fix + re-review", "size": 10.5, "color": DARK_MUTED, "align": PP_ALIGN.RIGHT}], align=PP_ALIGN.RIGHT)
box(s, 9.85, 3.50, 0.30, 0.42, MINT, kind=MSO_SHAPE.DOWN_ARROW)
box(s, 7.72, 4.00, 4.60, 1.32, rgb("123C36"), line=rgb("245F55"), radius=0.10)
text(s, 7.95, 4.11, 2.2, 0.5, [{"text": "ACCEPT", "size": 25, "bold": True, "font": "Cambria", "color": MINT}])
text(s, 7.95, 4.64, 4.15, 0.55, [{"text": "Re-review clean at final head; advisory items do not block.", "size": 12, "color": rgb("BFE2D8"), "line_spacing": 1.05}])
text(s, 7.72, 5.55, 4.60, 0.75, [{"text": "Verdict posted to the PR and the kanban card. A rejected card stays in Changes Requested until fixed and re-reviewed.", "size": 11.5, "color": DARK_MUTED, "line_spacing": 1.08}])
footer(s, 6, dark=True)
note(s, "3:40-5:15  This is the part I added explicitly. A read-only judge runs on every PR: Cloudflare's security-audit diff review plus edge-case/correctness review. Policy is deliberately thresholded: only Critical/Major block; Medium/Low findings are recorded as follow-ups. On PR #1 I deliberately seeded a critical issue on a feature branch (never on master); the judge rejected it, the card moved to Changes Requested, the fix was made and re-reviewed, and the final verdict was ACCEPT before human merge. Mention fail-closed behaviour and the post-merge safety net: a REJECT opens an auto-revert PR and blocks deployment.")

# ---------------- Slide 7 — Evidence ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "EVIDENCE", "Proof, not promises", "Everything in this demo is live, reproducible, and visible in the repository.")
stats = [
    ("73", "tests passing", "backend suite"),
    ("93%", "coverage", "above the 90% gate"),
    ("4", "Playwright shards", "all green in CI"),
    ("PR #1", "judge outcome", "REJECT → fix → ACCEPT"),
]
sw, sgap = 2.86, 0.16
for i, (val, lab, sub) in enumerate(stats):
    x = 0.70 + i * (sw + sgap)
    box(s, x, 1.88, sw, 2.20, WHITE, line=BORDER, radius=0.06)
    vsize = 34 if val == "PR #1" else 44
    text(s, x + 0.26, 2.10, sw - 0.5, 0.8, [{"text": val, "size": vsize, "bold": True, "font": "Cambria", "color": INK}])
    text(s, x + 0.26, 3.00, sw - 0.5, 0.3, [{"text": lab, "size": 14, "bold": True, "color": INK}])
    text(s, x + 0.26, 3.36, sw - 0.5, 0.4, [{"text": sub, "size": 11.5, "color": MUTED}])
box(s, 0.7, 4.40, 11.95, 1.38, PALE_TEAL, radius=0.06)
text(s, 0.96, 4.62, 5.5, 0.28, [{"text": "CI — green on the final PR", "size": 14, "bold": True, "color": TEAL_DARK}])
text(s, 0.96, 4.96, 5.5, 0.55, [{"text": "Backend tests  ·  Playwright 4 shards  ·  Docker Compose build  ·  workflow security lint  ·  pre-commit", "size": 12.3, "color": MUTED, "line_spacing": 1.06}])
text(s, 6.92, 4.62, 5.45, 0.28, [{"text": "Live local sandbox", "size": 14, "bold": True, "color": TEAL_DARK}])
text(s, 6.92, 4.96, 5.45, 0.55, [{"text": "localhost:8000  ·  localhost (Traefik)  ·  kanban at 127.0.0.1:6420", "size": 12.3, "color": MUTED, "line_spacing": 1.06}])
text(s, 0.7, 6.10, 11.9, 0.35, [{"text": "No cloud account used — the whole demo runs locally in Docker.", "size": 13, "color": MUTED, "italic": True}])
footer(s, 7)
note(s, "5:15-6:15  Use this as the evidence beat: 73 backend tests, 93% coverage against the 90% gate, Playwright across four shards, Docker Compose build, workflow security lint and pre-commit all green on the final PR. PR #1 carries the visible REJECT then ACCEPT judge comments. The local sandbox is live at localhost:8000 (plus Traefik at localhost) and the live board is at 127.0.0.1:6420. Note that no cloud account was used — everything runs locally in Docker.")

# ---------------- Slide 8 — Scaling model ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "SCALING MODEL", "From sandbox to enterprise scale", "Presentation-only: the demo stays on local Docker. The architecture evolves in four layers.")
scale_cards = [
    ("1", "Scale out — stateless first", "Load-balanced FastAPI replicas; APIs stay stateless. JWT today; shared Redis sessions when revocation is needed. Redis cache for hot reads; async queue + workers for slow work; Postgres read replicas and connection pooling."),
    ("2", "Resilience — plan for failure", "Multi-AZ deployment and a regional DR topology. Define RTO/RPO explicitly; test backups and restore. Know the failure domains; use health checks, rolling and canary releases."),
    ("3", "Data and integration — clear contracts", "Choose consistency vs latency deliberately; use replication and read models where fitting. Keep service contracts clear. Identity via Entra ID / managed identities; secrets in a vault; document dependencies."),
    ("4", "Operations — run it deliberately", "Observability: logs, metrics, traces and SLOs. Policy-as-code, least privilege and cost guardrails. Day-2: patching, capacity, DR drills and incident runbooks."),
]
cw, cgap = 5.88, 0.20
for i, (num, h1, body) in enumerate(scale_cards):
    col = i % 2
    row = i // 2
    x = 0.70 + col * (cw + cgap)
    y = 1.78 + row * 2.22
    box(s, x, y, cw, 2.04, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.24, y + 0.24, 0.44, PALE_TEAL, text=num, text_color=TEAL_DARK, size=12.5)
    text(s, x + 0.86, y + 0.22, cw - 1.1, 0.34, [{"text": h1, "size": 16, "bold": True, "color": INK}])
    text(s, x + 0.86, y + 0.66, cw - 1.08, 1.2, [{"text": body, "size": 12.4, "color": MUTED, "line_spacing": 1.08}])
text(s, 0.7, 6.42, 11.95, 0.35, [{"text": "Core principle: keep the stateless tier ephemeral and push state to resilient managed services.", "size": 13.5, "bold": True, "color": TEAL_DARK}])
footer(s, 8)
note(s, "6:15-7:30  This part is deliberately presentation-only; I did not build Redis, queue or HA in two days. Walk the model: API is stateless so horizontal scaling is natural; Postgres is the stateful tier; move slow work to a queue and workers; cache hot reads; session handling evolves from local JWT to a shared store when revocation is required. Resilience: multi-AZ, regional DR, explicit RTO/RPO and failure domains. Operations: observability, policy, cost and day-2 discipline.")

# ---------------- Slide 9 — Portability / heterogeneous ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "PORTABILITY + HETEROGENEOUS ESTATE", "One portable core, many environments", "Containers and PostgreSQL are the portability anchor; platform services plug in around a clear contract.")
clouds = [
    ("Azure", ["Container Apps / AKS", "Flexible PostgreSQL", "Key Vault · Entra ID"]),
    ("AWS", ["ECS / EKS", "RDS PostgreSQL", "Secrets Manager · IAM"]),
    ("GCP", ["Cloud Run / GKE", "Cloud SQL", "Secret Manager · IAM"]),
]
cw, cgap = 3.78, 0.25
for i, (name, lines) in enumerate(clouds):
    x = 0.70 + i * (cw + cgap)
    box(s, x, 1.78, cw, 2.62, WHITE, line=BORDER, radius=0.06)
    text(s, x + 0.30, 2.00, cw - 0.6, 0.4, [{"text": name, "size": 19, "bold": True, "color": INK}])
    text(s, x + 0.30, 2.42, cw - 0.6, 0.25, [{"text": "example mapping", "size": 11, "color": MUTED}])
    yy = 2.80
    for ln in lines:
        circle(s, x + 0.32, yy + 0.08, 0.12, TEAL)
        text(s, x + 0.58, yy, cw - 0.85, 0.3, [{"text": ln, "size": 13, "color": INK}])
        yy += 0.44
box(s, 0.7, 4.72, 11.93, 1.82, DARK, radius=0.05)
text(s, 0.98, 4.95, 6.0, 0.35, [{"text": "Heterogeneous reality", "size": 17, "bold": True, "color": WHITE}])
text(s, 0.98, 5.38, 11.25, 0.95, [{"text": "Public cloud + private cloud + VMs/hypervisors + Kubernetes — same container, configuration, identity and policy. The core stays portable; platform-specific services sit behind clear contracts.", "size": 13.5, "color": rgb("C3D4D8"), "line_spacing": 1.1}])
footer(s, 9)
note(s, "7:30-8:30  Explain that containers and PostgreSQL are the portability anchor: the same image and schema map to Azure Container Apps/AKS, AWS ECS/EKS and GCP Cloud Run/GKE, with each platform's managed database, secret manager and identity. In a heterogeneous estate you add private cloud, VMs/hypervisors and Kubernetes; what stays constant is packaging, configuration, identity, secrets and policy. The trade-off is managed-platform speed versus portability and control — decide per workload, keep the core portable.")

# ---------------- Slide 10 — Operations + closing (dark) ----------------
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, 0.7, 0.42, 10.0, 0.28, [{"text": "OPERATIONS + WHAT'S NEXT", "size": 11, "bold": True, "color": MINT}])
text(s, 0.7, 0.72, 11.2, 0.6, [{"text": "Run it well, then automate the safe parts", "size": 34, "bold": True, "font": "Cambria", "color": WHITE}])
text(s, 0.7, 1.34, 11.2, 0.35, [{"text": "Operational discipline is the foundation for agentic CI/CD.", "size": 15, "color": DARK_MUTED}])
ops = [
    ("1", "Observability", "Unified logs, metrics and traces (OpenTelemetry); SLOs and alerts tied to user journeys."),
    ("2", "Governance & security", "Policy-as-code, least privilege, audit trails and cost guardrails across environments."),
    ("3", "Day-2 operations", "Patching, capacity, backups, DR drills, incident response and runbooks."),
    ("4", "Evolution", "Judge gate in CI → automated remediation / auto-revert → policy-enforced agentic CI/CD."),
]
oy = 1.90
for num, h1, body in ops:
    circle(s, 0.72, oy + 0.01, 0.42, DARK3, text=num, text_color=MINT, size=12)
    text(s, 1.32, oy - 0.01, 6.1, 0.32, [{"text": h1, "size": 16.5, "bold": True, "color": WHITE}])
    text(s, 1.32, oy + 0.32, 6.0, 0.64, [{"text": body, "size": 13.1, "color": DARK_MUTED, "line_spacing": 1.08}])
    oy += 1.18
box(s, 7.85, 1.62, 4.78, 4.90, DARK2, radius=0.06)
text(s, 8.10, 1.75, 1.0, 0.6, [{"text": "“", "size": 48, "font": "Cambria", "bold": True, "color": MINT}])
text(s, 8.14, 2.50, 4.22, 1.75, [{"text": "A simple app.\nA real agentic workflow.\nJudgement built in.", "size": 24, "font": "Cambria", "bold": True, "color": WHITE, "line_spacing": 1.08}])
text(s, 8.14, 4.45, 4.2, 0.85, [{"text": "Architecture stays portable; agents stay bounded; humans keep the keys.", "size": 13.5, "color": DARK_MUTED, "line_spacing": 1.08}])
text(s, 8.14, 5.70, 4.2, 0.3, [{"text": "Muzammil Iftikhar  ·  Systems Limited", "size": 11, "color": MINT}])
footer(s, 10, dark=True)
note(s, "8:30-9:40  Close with the operating model: observability, governance and cost guardrails, then day-2 discipline. The evolution path is to put the judge gate in CI, automate remediation and auto-revert, and progressively move to policy-enforced agentic CI/CD — automating only what is safe. Finish with the three layers: a simple portable architecture, an agentic workflow built on context and skills, and judgement via a security-audit judge gate with human approval at the boundaries. Be explicit that local Docker deployment and scaling/Redis/OTel content are demonstration-level/narrative.")

# ---------------- Slide 11 — Appendix ----------------
s = prs.slides.add_slide(BLANK)
bg(s, LIGHT)
header(s, "APPENDIX", "If asked for detail", "Evidence and honest limits.")
box(s, 0.7, 1.72, 5.88, 4.78, WHITE, line=BORDER, radius=0.06)
box(s, 6.78, 1.72, 5.88, 4.78, WHITE, line=BORDER, radius=0.06)
text(s, 0.98, 1.94, 5.3, 0.35, [{"text": "Evidence", "size": 18, "bold": True, "color": INK}])
text(s, 7.06, 1.94, 5.3, 0.35, [{"text": "Honest limits", "size": 18, "bold": True, "color": INK}])
ev = [
    "Repo + PR: github.com/muzammil-iftikhar/interview-assessment (PR #1 merged)",
    "Local sandbox: localhost:8000 (API + SPA) · localhost (Traefik); docs at /docs",
    "Live kanban: 127.0.0.1:6420 (Backlog.md)",
    "CI: backend tests · Playwright 4 shards · Docker Compose build · workflow security lint · pre-commit",
    "Judge: REJECT → fix → ACCEPT comments visible on PR #1",
]
lim = [
    "Local Docker deployment only; no cloud account used.",
    "Redis, async queue, HA and OpenTelemetry are scaling narrative, not implemented.",
    "Minor code-level advisories are tracked as follow-up items, not merge blockers.",
    "Judge CI workflow is ready and gated behind repository variables and secrets.",
    "Template dev secrets are local-only; rotate and manage them in production.",
]
for col, items in [(0, ev), (1, lim)]:
    x = 0.98 if col == 0 else 7.06
    yy = 2.42
    for it in items:
        circle(s, x, yy + 0.08, 0.11, TEAL)
        text(s, x + 0.25, yy, 5.0, 0.68, [{"text": it, "size": 12.4, "color": MUTED, "line_spacing": 1.06}])
        yy += 0.76
footer(s, 11)
note(s, "Appendix — use only if asked for specifics. Repo and PR links, local URLs, CI evidence and the judge verdict trail are live. State the limits honestly: local Docker only; Redis/queue/HA/OTel are narrative; minor advisories are follow-ups; the judge workflow is gated behind repo secrets/variables for the demo; dev secrets must be managed properly in production.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
