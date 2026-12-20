#!/usr/bin/env python3
"""Build the simplified, visually designed interview deck with python-pptx."""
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

DARK = rgb("0C1F2A"); DARK2 = rgb("12303D"); DARK3 = rgb("173D4A")
LIGHT = rgb("F4F7F8"); WHITE = rgb("FFFFFF"); INK = rgb("0C1F2A")
MUTED = rgb("5B6E78"); TEAL = rgb("0E8F84"); TEAL_DARK = rgb("0B6E63")
MINT = rgb("6EE0CB"); AMBER = rgb("F2A93B"); AMBER_BG = rgb("FCEDD2"); AMBER_TXT = rgb("8A5A0A")
CORAL = rgb("FF6B5C"); CORAL_BG = rgb("FFE7E4"); CORAL_TXT = rgb("A52E22")
SOFT = rgb("EDF2F6"); BORDER = rgb("D7E2E4"); PALE_TEAL = rgb("E5F2EF"); DARK_MUTED = rgb("A9C1C7")

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def bg(slide, color):
    fill = slide.background.fill; fill.solid(); fill.fore_color.rgb = color

def box(slide, x, y, w, h, fill, line=None, radius=0.08, kind=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        try: sh.adjustments[0] = radius
        except Exception: pass
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line; sh.line.width = Pt(1)
    sh.shadow.inherit = False
    return sh

def circle(slide, x, y, d, fill, text=None, text_color=WHITE, size=13, bold=True):
    sh = box(slide, x, y, d, d, fill, kind=MSO_SHAPE.OVAL)
    if text:
        tf = sh.text_frame; tf.clear()
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = text
        r.font.name = "Calibri"; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = text_color
    return sh

def text(slide, x, y, w, h, blocks, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    first = True
    for b in blocks:
        lines = str(b.get("text", "")).split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            p.alignment = b.get("align", align)
            p.line_spacing = b.get("line_spacing", 1.02)
            p.space_before = Pt(b.get("space_before", 0) if i == 0 else 0)
            p.space_after = Pt(b.get("space_after", 0) if i == len(lines) - 1 else 0)
            r = p.add_run(); r.text = line
            f = r.font; f.name = b.get("font", "Calibri"); f.size = Pt(b.get("size", 14))
            f.bold = b.get("bold", False); f.italic = b.get("italic", False); f.color.rgb = b.get("color", INK)
    return tb

def note(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt

def footer(slide, idx, dark=False):
    c = rgb("6F8A93") if dark else MUTED
    text(slide, 0.7, 7.12, 8.0, 0.25, [{"text": "Muzammil Iftikhar  ·  Systems Limited  ·  21 December 2026", "size": 9, "color": c}])
    text(slide, 11.8, 7.12, 0.85, 0.25, [{"text": f"{idx:02d} / 09", "size": 9, "color": c, "align": PP_ALIGN.RIGHT}], align=PP_ALIGN.RIGHT)

def header(slide, kicker, title, subtitle=None):
    text(slide, 0.7, 0.42, 10.0, 0.28, [{"text": kicker, "size": 11, "bold": True, "color": TEAL_DARK}])
    text(slide, 0.7, 0.72, 11.9, 0.65, [{"text": title, "size": 34, "bold": True, "font": "Cambria", "color": INK}])
    if subtitle:
        text(slide, 0.7, 1.34, 11.9, 0.35, [{"text": subtitle, "size": 15, "color": MUTED}])

# ---------------- Slide 1 — Cover ----------------
s = prs.slides.add_slide(BLANK); bg(s, DARK)
ring = box(s, 8.25, 0.55, 5.8, 5.8, DARK, kind=MSO_SHAPE.OVAL)
ring.fill.background(); ring.line.color.rgb = DARK3; ring.line.width = Pt(1.25)
box(s, 8.45, 1.30, 4.2, 4.95, DARK2, radius=0.075)
text(s, 8.78, 1.64, 3.6, 0.25, [{"text": "WHAT THIS DEMO SHOWS", "size": 10.5, "bold": True, "color": MINT}])
pillars = [
    ("01", "The app", "React · FastAPI · PostgreSQL."),
    ("02", "Agentic process", "Spec · subagents · worktrees."),
    ("03", "Judge gate", "REJECT → fix → ACCEPT."),
]
py = 2.18
for num, h1, body in pillars:
    circle(s, 8.78, py, 0.50, DARK3, text=num, text_color=MINT, size=11.5)
    text(s, 9.45, py - 0.03, 2.9, 0.3, [{"text": h1, "size": 17, "bold": True, "color": WHITE}])
    text(s, 9.45, py + 0.32, 2.9, 0.4, [{"text": body, "size": 13, "color": DARK_MUTED}])
    py += 1.42
text(s, 0.8, 1.22, 7.2, 0.3, [{"text": "SOLUTIONS ARCHITECT INTERVIEW", "size": 12, "bold": True, "color": MINT}])
text(s, 0.8, 1.66, 7.1, 1.9, [{"text": "Agentic\nApplication Delivery", "size": 48, "bold": True, "font": "Cambria", "color": WHITE, "line_spacing": 0.95}])
text(s, 0.8, 3.72, 6.7, 1.05, [{"text": "A working app, an agentic engineering process, and a judge gate that earns trust.", "size": 20, "color": rgb("C7D6DA"), "line_spacing": 1.1}])
circle(s, 0.82, 5.42, 0.16, AMBER)
text(s, 1.12, 5.32, 6.0, 0.35, [{"text": "Muzammil Iftikhar", "size": 18, "bold": True, "color": WHITE}])
text(s, 1.12, 5.72, 6.0, 0.3, [{"text": "Systems Limited  ·  Monday, 21 December 2026", "size": 13, "color": DARK_MUTED}])
note(s, "0:00-0:30  Open: 'For the prepared exercise I used an open-source starter to demonstrate an end-to-end agentic engineering workflow and the architecture around it.' Today: the app and its stack, the agentic process we will demo, the architecture, demo evidence, the judge gate, and how it scales.")

# ---------------- Slide 2 — The app ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "APPLICATION OVERVIEW", "The app", "Multi-user item tracker: log in, create and edit items with tags, and filter by tag.")
rows = [
    ("1", "React frontend", "Login, items list, add/edit form and tag filter.", TEAL),
    ("2", "FastAPI backend (Python)", "REST API, JWT auth, SQLModel/SQLAlchemy and Alembic migrations.", TEAL),
    ("3", "PostgreSQL database", "Stores users and items, including the tags used for filtering.", TEAL),
    ("4", "Docker Compose", "Runs the app, database and Traefik proxy locally.", AMBER),
]
ry = 1.88
for num, h1, body, col in rows:
    circle(s, 0.74, ry + 0.03, 0.42, PALE_TEAL if col == TEAL else AMBER_BG, text=num, text_color=TEAL_DARK if col == TEAL else AMBER_TXT, size=13)
    text(s, 1.34, ry - 0.01, 6.1, 0.3, [{"text": h1, "size": 15.5, "bold": True, "color": INK}])
    text(s, 1.34, ry + 0.31, 6.1, 0.42, [{"text": body, "size": 13.2, "color": MUTED, "line_spacing": 1.05}])
    ry += 0.94
box(s, 0.7, 5.60, 6.95, 0.78, PALE_TEAL, radius=0.12)
text(s, 0.96, 5.79, 6.45, 0.4, [{"text": "One Docker Compose stack: app at localhost:8000, API docs at /docs.", "size": 13.5, "bold": True, "color": TEAL_DARK}])
# stylised product view
box(s, 8.02, 1.36, 4.6, 5.55, WHITE, line=BORDER, radius=0.05)
box(s, 8.22, 1.58, 4.2, 0.46, SOFT, radius=0.25)
circle(s, 8.38, 1.72, 0.16, CORAL); circle(s, 8.62, 1.72, 0.16, AMBER); circle(s, 8.86, 1.72, 0.16, MINT)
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
text(s, 8.15, 6.30, 4.35, 0.3, [{"text": "Product view: items, tags and tag filter", "size": 11, "color": MUTED, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
footer(s, 2)
note(s, "0:30-1:20  Cover the app itself: it is a multi-user item tracker. Users log in, create and edit items with titles, descriptions and tags, delete items, and filter by tag. The frontend is React; the backend is FastAPI in Python; the database is PostgreSQL; everything runs locally in Docker Compose with Traefik. I started from the official FastAPI full-stack template, so auth, migrations, the generated API client and tests were already in place; the work is about the delivery workflow. Keep this to about 40 seconds.")

# ---------------- Slide 3 — Feature workflow ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "WHAT WE WILL DEMO", "The feature workflow", "clarify → spec → plan → implement → verify → PR → judge → merge.")
steps = [
    ("1", "/feature --name", "Branch + clarify", "Create feat/<name>; ask questions unless told not to."),
    ("2", "spec", "Spec approval", "Worker drafts spec; you review/edit and approve."),
    ("3", "plan", "Plan + cards", "Sequential/parallel tasks; Backlog cards labeled by branch."),
    ("4", "implement", "Subagent build", "Orchestrator delegates tasks; parallel work in worktrees."),
    ("5", "verify", "Local test gate", "Docker rebuild, Playwright, Chrome DevTools; you test."),
    ("6", "PR + judge", "Ship", "ACCEPT → Ready to Merge; lead merges; image publishes."),
]
cw, gap = 1.855, 0.16
for i, (num, cmd, h1, body) in enumerate(steps):
    x = 0.7 + i * (cw + gap)
    box(s, x, 1.82, cw, 3.0, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.18, 2.00, 0.40, PALE_TEAL, text=num, text_color=TEAL_DARK, size=11.5)
    text(s, x + 0.18, 2.48, cw - 0.30, 0.34, [{"text": cmd, "size": 14.5, "bold": True, "font": "Cambria", "color": INK}])
    text(s, x + 0.18, 2.86, cw - 0.30, 0.30, [{"text": h1, "size": 11.3, "bold": True, "color": TEAL_DARK}])
    text(s, x + 0.18, 3.18, cw - 0.30, 1.45, [{"text": body, "size": 11.0, "color": MUTED, "line_spacing": 1.08}])
box(s, 0.7, 5.05, 11.93, 1.10, PALE_TEAL, radius=0.1)
text(s, 0.96, 5.23, 11.4, 0.30, [{"text": "Project-local pi extension: /feature --name <name> · skill: feature-workflow · cards labeled branch:<name>", "size": 13, "bold": True, "color": TEAL_DARK}])
text(s, 0.96, 5.60, 11.4, 0.30, [{"text": "Demoed live: Backlog.md kanban · worker subagents · git worktrees · MCP tool calls", "size": 12.5, "color": TEAL_DARK}])
footer(s, 3)
note(s, "1:20-2:20  This is the feature workflow used in the demo. /feature --name creates feat/<name> first, then clarifies unless told not to. A worker writes the spec; you review and approve it. A worker writes the plan; the orchestrator creates one Backlog card per task labeled with the feature branch. Implementation is delegated to worker subagents; parallel tasks use git worktrees and merge back into the feature branch. Verification rebuilds Docker, runs Playwright and Chrome DevTools, and pauses for your local test. Only after your approval does it open the PR; the GitHub Actions Judge runs automatically, rejects Critical/High findings into Changes Requested, or accepts and moves cards to Ready to Merge for a human lead to merge. On merge, the publish workflow pushes muuzii/interview-assessment to Docker Hub; local stack update is requested from the pi agent. The main session stays the orchestrator throughout.")

# ---------------- Slide 4 — Architecture image ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
s.shapes.add_picture(IMG + "architecture.png", 0, 0, width=prs.slide_width, height=prs.slide_height)
note(s, "2:20-3:10  Point top to bottom: (1) the agent workbench with the pi orchestrator, worker subagents and worktrees, live Backlog board, and MCP servers; (2) delivery and governance: feature branch and PR, CI checks, the read-only Judge gate using the Cloudflare security-audit skill, ACCEPT/REJECT, human merge, post-merge audit, and Docker Hub publish; (3) local Docker Compose runtime: browser → Traefik → FastAPI container serving the API and built React SPA → PostgreSQL 18, with Playwright test profile. Emphasise local Docker on purpose: no cloud dependency, fully reproducible; local stack update is a manual pi pull after publish.")

# ---------------- Slide 5 — Live evidence ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "DEMO EVIDENCE", "Results from the demo run", "Board stages, test and CI results, and the judge outcome.")
stats = [
    ("73", "tests passing", "backend suite"),
    ("93%", "coverage", "above the 90% gate"),
    ("4", "Playwright shards", "all green in CI"),
    ("PR #1", "judge outcome", "REJECT → fix → ACCEPT"),
]
sw, sgap = 2.86, 0.16
for i, (val, lab, sub) in enumerate(stats):
    x = 0.70 + i * (sw + sgap)
    box(s, x, 1.82, sw, 2.05, WHITE, line=BORDER, radius=0.06)
    vsize = 32 if val == "PR #1" else 42
    text(s, x + 0.26, 2.05, sw - 0.5, 0.75, [{"text": val, "size": vsize, "bold": True, "font": "Cambria", "color": INK}])
    text(s, x + 0.26, 2.86, sw - 0.5, 0.3, [{"text": lab, "size": 14, "bold": True, "color": INK}])
    text(s, x + 0.26, 3.22, sw - 0.5, 0.35, [{"text": sub, "size": 11.5, "color": MUTED}])
box(s, 0.7, 4.22, 11.93, 1.18, PALE_TEAL, radius=0.06)
text(s, 0.95, 4.40, 6.0, 0.28, [{"text": "One board, every stage", "size": 13.5, "bold": True, "color": TEAL_DARK}])
stages = ["Backlog", "In Progress", "Review", "Judge Running", "Changes Requested", "Done"]
pw, pg = 1.78, 0.10
px = 0.95
for i, st in enumerate(stages):
    fill, col, line = WHITE, INK, BORDER
    if st == "Judge Running": fill, col, line = AMBER_BG, AMBER_TXT, AMBER_BG
    if st == "Changes Requested": fill, col, line = CORAL_BG, CORAL_TXT, CORAL_BG
    box(s, px + i * (pw + pg), 4.78, pw, 0.40, fill, line=line, radius=0.5)
    text(s, px + i * (pw + pg), 4.865, pw, 0.22, [{"text": st, "size": 10.3, "bold": True, "color": col, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
text(s, 0.95, 5.62, 11.3, 0.3, [{"text": "3 parallel worktree tasks  ·  MCP in use: GitHub · Context7 · chrome-devtools", "size": 14, "color": INK}])
text(s, 0.95, 6.06, 11.3, 0.3, [{"text": "Live locally: app localhost:8000  ·  kanban localhost:6420", "size": 14, "color": INK}])
footer(s, 5)
note(s, "3:10-4:20  This is the evidence: 73 backend tests at 93% coverage, Playwright across four shards, Docker Compose build, workflow security lint and pre-commit all green on the final PR. PR #1 carries the visible REJECT then ACCEPT judge comments. The board has six stages; 13 cards done, 2 in flight. Three parallel tasks ran in separate worktrees (backend, frontend, ops/CI) with scout → researcher → worker subagents; MCP in use: GitHub for PRs/comments, Context7 for docs grounding, chrome-devtools for live browser verification. Local sandbox at localhost:8000; kanban at localhost:6420. No cloud account used.")

# ---------------- Slide 6 — Judge gate (dark) ----------------
s = prs.slides.add_slide(BLANK); bg(s, DARK)
text(s, 0.7, 0.42, 10.0, 0.28, [{"text": "JUDGE GATE", "size": 11, "bold": True, "color": MINT}])
text(s, 0.7, 0.72, 11.0, 0.6, [{"text": "Review at agent speed", "size": 34, "bold": True, "font": "Cambria", "color": WHITE}])
text(s, 0.7, 1.34, 11.0, 0.35, [{"text": "A read-only judge reviews every PR before merge for security and edge cases.", "size": 15, "color": DARK_MUTED}])
left = [
    ("1", "Read-only by design", "Cloudflare security-audit + edge-case review. No write access."),
    ("2", "Block only what matters", "Critical / High block. Everything else is a follow-up."),
    ("3", "Human at the boundary", "ACCEPT → human merge. Post-merge REJECT → revert PR."),
]
ly = 2.05
for num, h1, body in left:
    circle(s, 0.72, ly + 0.02, 0.44, DARK3, text=num, text_color=MINT, size=12.5)
    text(s, 1.35, ly, 5.5, 0.32, [{"text": h1, "size": 17.5, "bold": True, "color": WHITE}])
    text(s, 1.35, ly + 0.37, 5.45, 0.75, [{"text": body, "size": 14, "color": DARK_MUTED, "line_spacing": 1.08}])
    ly += 1.43
box(s, 7.40, 1.58, 5.25, 4.95, DARK2, radius=0.06)
text(s, 7.72, 1.84, 4.6, 0.25, [{"text": "PR #1 · LIVE DEMO", "size": 10.5, "bold": True, "color": MINT}])
box(s, 7.72, 2.18, 4.60, 1.34, rgb("3A2324"), line=rgb("693D3A"), radius=0.1)
text(s, 7.95, 2.29, 2.2, 0.5, [{"text": "REJECT", "size": 25, "bold": True, "font": "Cambria", "color": CORAL}])
text(s, 7.95, 2.82, 4.15, 0.55, [{"text": "Critical issue seeded on a feature branch, never on master.", "size": 12.5, "color": rgb("E0C4C1"), "line_spacing": 1.05}])
text(s, 7.72, 3.60, 1.55, 0.3, [{"text": "fix + re-review", "size": 10.5, "color": DARK_MUTED, "align": PP_ALIGN.RIGHT}], align=PP_ALIGN.RIGHT)
box(s, 9.85, 3.54, 0.30, 0.42, MINT, kind=MSO_SHAPE.DOWN_ARROW)
box(s, 7.72, 4.05, 4.60, 1.34, rgb("123C36"), line=rgb("245F55"), radius=0.1)
text(s, 7.95, 4.16, 2.2, 0.5, [{"text": "ACCEPT", "size": 25, "bold": True, "font": "Cambria", "color": MINT}])
text(s, 7.95, 4.69, 4.15, 0.55, [{"text": "Clean re-review at final head; advisories do not block.", "size": 12.5, "color": rgb("BFE2D8"), "line_spacing": 1.05}])
text(s, 7.72, 5.62, 4.60, 0.7, [{"text": "Verdict posted to the PR and the board. A rejected card stays in Changes Requested until fixed.", "size": 12, "color": DARK_MUTED, "line_spacing": 1.08}])
footer(s, 6, dark=True)
note(s, "4:20-6:00  This is the part I added on top of the demo. A read-only judge runs on every PR: Cloudflare's security-audit diff review plus edge-case review. Only Critical/High findings block; Medium and Low become advisory follow-ups. On PR #1 a critical issue was deliberately seeded on a feature branch (never on master). The judge rejected it, the card moved to Changes Requested, we fixed it and re-reviewed, and the final verdict was ACCEPT before human merge. After merge, a REJECT opens an auto-revert PR and blocks deployment. That fail-closed behaviour matters.")

# ---------------- Slide 7 — Scaling and resilience ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "SCALING", "How it scales", "For discussion after the demo; the local Docker stack is the starting point.")
cols = [
    ("1", "Scale out", [
        "Stateless FastAPI replicas behind a load balancer",
        "Redis cache for hot reads; queue and workers for slow jobs",
        "PostgreSQL read replicas and connection pooling",
        "Health checks, rolling and canary releases",
    ]),
    ("2", "Resilience", [
        "Deploy across at least two availability zones",
        "Regional DR with explicit RTO and RPO",
        "Tested backups and restore drills",
        "Backward-compatible migrations during rollout",
    ]),
]
cw, cgap = 5.80, 0.33
for i, (num, h1, items) in enumerate(cols):
    x = 0.70 + i * (cw + cgap)
    box(s, x, 1.82, cw, 3.50, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.28, 2.08, 0.50, PALE_TEAL, text=num, text_color=TEAL_DARK, size=14)
    text(s, x + 0.95, 2.10, cw - 1.2, 0.4, [{"text": h1, "size": 19, "bold": True, "color": INK}])
    yy = 2.88
    for it in items:
        circle(s, x + 0.34, yy + 0.07, 0.11, TEAL)
        text(s, x + 0.60, yy, cw - 0.92, 0.42, [{"text": it, "size": 14, "color": MUTED, "line_spacing": 1.05}])
        yy += 0.60
box(s, 0.7, 5.65, 11.93, 0.72, PALE_TEAL, radius=0.1)
text(s, 0.96, 5.85, 11.4, 0.35, [{"text": "Design plan for discussion: these pieces are not built in the local Docker demo.", "size": 14, "bold": True, "color": TEAL_DARK}])
footer(s, 7)
note(s, "6:00-7:20  For discussion only; the demo stays on local Docker. Scale out: stateless FastAPI replicas behind a load balancer; Redis for cache and a queue plus workers for slow work; PostgreSQL read replicas and connection pooling; health checks and rolling or canary releases. Resilience: at least two availability zones, regional DR with explicit RTO and RPO, tested backups and restore drills, and backward-compatible migrations during rollout. Mention that these pieces are planned, not built in the local demo.")

# ---------------- Slide 8 — Portability ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "PORTABILITY", "Portable across cloud and mixed environments", "Same containers and PostgreSQL; adapt the surrounding managed services.")
cols = [
    ("1", "Public cloud", [
        "Azure: Container Apps or AKS, plus Flexible Server",
        "AWS: ECS or EKS, plus RDS",
        "GCP: Cloud Run or GKE, plus Cloud SQL",
    ]),
    ("2", "Heterogeneous estate", [
        "Private cloud, VMs and hypervisors",
        "Kubernetes on-prem or in cloud",
        "OCI images, Helm and GitOps for consistent delivery",
    ]),
    ("3", "Identity and operations", [
        "OIDC / SSO and workload identity",
        "Secrets in Key Vault, KMS or Vault",
        "Observability, policy-as-code and cost controls",
    ]),
]
cw, cgap = 3.85, 0.19
for i, (num, h1, items) in enumerate(cols):
    x = 0.70 + i * (cw + cgap)
    box(s, x, 1.82, cw, 3.66, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.25, 2.06, 0.48, PALE_TEAL, text=num, text_color=TEAL_DARK, size=13.5)
    text(s, x + 0.88, 2.08, cw - 1.05, 0.4, [{"text": h1, "size": 16, "bold": True, "color": INK}])
    yy = 2.78
    for it in items:
        circle(s, x + 0.30, yy + 0.07, 0.11, TEAL)
        text(s, x + 0.56, yy, cw - 0.82, 0.68, [{"text": it, "size": 13.2, "color": MUTED, "line_spacing": 1.05}])
        yy += 0.84
box(s, 0.7, 5.66, 11.93, 0.72, PALE_TEAL, radius=0.1)
text(s, 0.96, 5.86, 11.4, 0.35, [{"text": "Trade-off: managed services reduce operations; a portable core reduces lock-in.", "size": 14, "bold": True, "color": TEAL_DARK}])
footer(s, 8)
note(s, "7:20-8:40  Portability: containers and PostgreSQL anchor the core. On Azure that maps to Container Apps or AKS with Flexible Server; on AWS to ECS or EKS with RDS; on GCP to Cloud Run or GKE with Cloud SQL. In a mixed estate add private cloud, VMs and hypervisors, and Kubernetes on-prem or in cloud, with consistent OCI images, Helm and GitOps. Identity and secrets stay external: OIDC/SSO, workload identity, Key Vault, KMS or Vault. Day-2 needs observability, policy-as-code and cost controls. Trade-off: managed services reduce operations; a portable core reduces lock-in, so decide per workload.")

# ---------------- Slide 9 — Takeaways (dark) ----------------
s = prs.slides.add_slide(BLANK); bg(s, DARK)
text(s, 0.7, 0.42, 10.0, 0.28, [{"text": "TAKEAWAYS", "size": 11, "bold": True, "color": MINT}])
text(s, 0.7, 0.72, 7.0, 0.6, [{"text": "What I'd bring to the role", "size": 34, "bold": True, "font": "Cambria", "color": WHITE}])
take = [
    ("1", "Context beats prompts", "Spec, skills and board cards make agents predictable."),
    ("2", "Visibility earns autonomy", "Parallel agents need clear control points and approvals."),
    ("3", "Automate the safe parts", "Gate reviews in CI; keep humans at merge and production."),
]
ty = 1.80
for num, h1, body in take:
    circle(s, 0.72, ty + 0.02, 0.46, DARK3, text=num, text_color=MINT, size=12.5)
    text(s, 1.35, ty - 0.02, 5.9, 0.34, [{"text": h1, "size": 19, "bold": True, "color": WHITE}])
    text(s, 1.35, ty + 0.38, 5.8, 0.4, [{"text": body, "size": 14.5, "color": DARK_MUTED}])
    ty += 1.48
box(s, 7.65, 1.55, 5.0, 4.90, DARK2, radius=0.06)
text(s, 7.95, 1.68, 1.0, 0.6, [{"text": "“", "size": 48, "font": "Cambria", "bold": True, "color": MINT}])
text(s, 8.00, 2.45, 4.35, 1.9, [{"text": "A working app.\nA real agentic workflow.\nA judge gate that earns trust.", "size": 25, "font": "Cambria", "bold": True, "color": WHITE, "line_spacing": 1.08}])
text(s, 8.00, 4.75, 4.3, 0.8, [{"text": "Architecture stays portable; agents stay bounded; humans keep the keys.", "size": 14, "color": DARK_MUTED, "line_spacing": 1.08}])
text(s, 8.00, 5.80, 4.2, 0.3, [{"text": "Muzammil Iftikhar  ·  Systems Limited", "size": 11, "color": MINT}])
footer(s, 9, dark=True)
note(s, "8:40-9:40  Close with three takeaways: context beats prompts; visibility earns autonomy; automate the safe parts. Then the line: architecture stays portable, agents stay bounded, humans keep the keys. If asked about limits, say honestly: local Docker only; Redis, queue, HA and OpenTelemetry are narrative only, not built; minor code-level advisories are tracked as follow-ups; the CI judge is gated behind repository variables/secrets in this demo; dev secrets are local-only. Repo/PR: github.com/muzammil-iftikhar/interview-assessment (PR #1). Live: localhost:8000, kanban localhost:6420.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
