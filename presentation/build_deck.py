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
    text(slide, 11.8, 7.12, 0.85, 0.25, [{"text": f"{idx:02d} / 08", "size": 9, "color": c, "align": PP_ALIGN.RIGHT}], align=PP_ALIGN.RIGHT)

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
    ("02", "Agentic process", "Spec · plan · board · verify."),
    ("03", "Judge gate", "REJECT → fix → ACCEPT."),
]
py = 2.18
for num, h1, body in pillars:
    circle(s, 8.78, py, 0.50, DARK3, text=num, text_color=MINT, size=11.5)
    text(s, 9.45, py - 0.03, 2.9, 0.3, [{"text": h1, "size": 17, "bold": True, "color": WHITE}])
    text(s, 9.45, py + 0.32, 2.9, 0.4, [{"text": body, "size": 13, "color": DARK_MUTED}])
    py += 1.42
text(s, 0.8, 1.22, 7.2, 0.3, [{"text": "SOLUTIONS ARCHITECT INTERVIEW", "size": 12, "bold": True, "color": MINT}])
text(s, 0.8, 1.66, 7.1, 1.9, [{"text": "Interview\nAssessment", "size": 48, "bold": True, "font": "Cambria", "color": WHITE, "line_spacing": 0.95}])
text(s, 0.8, 3.72, 6.7, 1.05, [{"text": "A simple full stack app, an agentic engineering process, and a judge gate that earns trust.", "size": 20, "color": rgb("C7D6DA"), "line_spacing": 1.1}])
circle(s, 0.82, 5.42, 0.16, AMBER)
text(s, 1.12, 5.32, 6.0, 0.35, [{"text": "Muzammil Iftikhar", "size": 18, "bold": True, "color": WHITE}])
text(s, 1.12, 5.72, 6.0, 0.3, [{"text": "Systems Limited  ·  Monday, 21 December 2026", "size": 13, "color": DARK_MUTED}])
note(s, "0:00-0:30  Open: 'For the prepared exercise I used an open-source starter to demonstrate an end-to-end agentic engineering workflow and the architecture around it.' Today: the app stack, the agentic feature workflow, the live kanban board, the MCP tools, the architecture, portability, and takeaways.")

# ---------------- Slide 2 — The app ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "APPLICATION OVERVIEW", "The app")
rows = [
    ("1", "React frontend", "Login, items list, add/edit form and tag filter.", TEAL),
    ("2", "FastAPI backend (Python)", "REST API, JWT auth, SQLModel/SQLAlchemy and Alembic migrations.", TEAL),
    ("3", "PostgreSQL database", "Stores users and items, including the tags used for filtering.", TEAL),
    ("4", "Docker Compose", "Runs the app, database and Traefik proxy locally.", AMBER),
]
cw, cgap = 2.86, 0.16
for i, (num, h1, body, col) in enumerate(rows):
    x = 0.7 + i * (cw + cgap)
    box(s, x, 1.78, cw, 2.55, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.24, 2.02, 0.46, PALE_TEAL if col == TEAL else AMBER_BG, text=num, text_color=TEAL_DARK if col == TEAL else AMBER_TXT, size=13)
    text(s, x + 0.24, 2.68, cw - 0.45, 0.62, [{"text": h1, "size": 15, "bold": True, "color": INK, "line_spacing": 1.0}])
    text(s, x + 0.24, 3.38, cw - 0.45, 0.95, [{"text": body, "size": 12.5, "color": MUTED, "line_spacing": 1.08}])
box(s, 0.7, 4.95, 11.93, 0.78, PALE_TEAL, radius=0.12)
text(s, 0.96, 5.14, 11.4, 0.4, [{"text": "One Docker Compose stack: app at localhost:8000, API docs at /docs.", "size": 13.5, "bold": True, "color": TEAL_DARK}])
footer(s, 2)
note(s, "0:30-1:20  Cover the app stack: React frontend, FastAPI backend with JWT auth and Alembic migrations, PostgreSQL database, and Docker Compose with Traefik. I will show the running app live in the demo rather than a static mockup. Keep this to about 40 seconds.")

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
    box(s, x, 1.82, cw, 4.20, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.18, 2.00, 0.40, PALE_TEAL, text=num, text_color=TEAL_DARK, size=11.5)
    text(s, x + 0.18, 2.48, cw - 0.30, 0.34, [{"text": cmd, "size": 14.5, "bold": True, "font": "Cambria", "color": INK}])
    text(s, x + 0.18, 2.86, cw - 0.30, 0.30, [{"text": h1, "size": 11.3, "bold": True, "color": TEAL_DARK}])
    text(s, x + 0.18, 3.22, cw - 0.30, 2.55, [{"text": body, "size": 12.0, "color": MUTED, "line_spacing": 1.12}])
footer(s, 3)
note(s, "1:20-2:20  This is the feature workflow used in the demo. /feature --name creates feat/<name> first, then clarifies unless told not to. A worker writes the spec; you review and approve it. A worker writes the plan; the orchestrator creates one Backlog card per task labeled with the feature branch. Implementation is delegated to worker subagents; parallel tasks use git worktrees and merge back into the feature branch. Verification rebuilds Docker, runs Playwright and Chrome DevTools, and pauses for your local test. Only after your approval does it open the PR; the GitHub Actions Judge runs automatically, rejects Critical/High findings into Changes Requested, or accepts and moves cards to Ready to Merge for a human lead to merge. On merge, the publish workflow pushes muuzii/interview-assessment to Docker Hub; local stack update is requested from the pi agent. The main session stays the orchestrator throughout.")

# ---------------- Slide 4 — Kanban board ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "TASK BOARD", "Live kanban board", "Backlog.md board with branch-labeled cards across the lifecycle stages.")
s.shapes.add_picture(IMG + "kanban-board.png", Inches(0.7), Inches(1.78), width=Inches(11.93))
footer(s, 4)
note(s, "2:20-2:50  The live Backlog.md board shows the lifecycle columns: Backlog, In Progress, Review, Judge Running, Ready to Merge, Changes Requested, and Done. Cards are labeled with the feature branch so parallel work stays identifiable. During the demo, cards move with each workflow phase.")

# ---------------- Slide 5 — MCP servers ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "TOOLING", "MCPs in use", "Model Context Protocol servers connected to pi for the demo.")
mcps = [
    ("1", "GitHub MCP", "Pull requests, checks, comments and repository operations.", "github"),
    ("2", "Context7 MCP", "Up-to-date library and framework documentation.", "context7"),
    ("3", "Chrome DevTools MCP", "Live browser verification: UI, console, network and screenshots.", "chrome-devtools"),
]
cw, cgap = 3.85, 0.19
for i, (num, h1, body, tag) in enumerate(mcps):
    x = 0.7 + i * (cw + cgap)
    box(s, x, 1.82, cw, 3.60, WHITE, line=BORDER, radius=0.06)
    circle(s, x + 0.25, 2.06, 0.48, PALE_TEAL, text=num, text_color=TEAL_DARK, size=13.5)
    text(s, x + 0.88, 2.08, cw - 1.05, 0.45, [{"text": h1, "size": 17, "bold": True, "color": INK}])
    text(s, x + 0.28, 2.92, cw - 0.56, 1.35, [{"text": body, "size": 14, "color": MUTED, "line_spacing": 1.10}])
    box(s, x + 0.28, 4.62, 1.45, 0.34, PALE_TEAL, radius=0.5)
    text(s, x + 0.28, 4.70, 1.45, 0.22, [{"text": tag, "size": 10, "bold": True, "color": TEAL_DARK, "align": PP_ALIGN.CENTER}], align=PP_ALIGN.CENTER)
footer(s, 5)
note(s, "2:50-3:20  MCP servers connected to pi: GitHub for pull requests, checks, comments and repository operations; Context7 for current library and framework documentation; Chrome DevTools for live browser verification, including UI, console and network checks. GitHub is configured in the project .pi/mcp.json; Context7 and Chrome DevTools are global, with a live attach mode for Chrome DevTools.")

# ---------------- Slide 6 — Architecture image ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
s.shapes.add_picture(IMG + "architecture.png", 0, 0, width=prs.slide_width, height=prs.slide_height)
note(s, "3:20-4:10  Walk the AI-DLC lifecycle left to right, then down: Agent → Feature → Spec → Plan → Backlog → Implement, then Verify → PR → Judge → Human Merge → Publish → Local Update. Highlight Judge (security + edge-case review, --fail-on high, REJECT → fix) and Human Merge (Ready to Merge, lead clicks Merge). Bottom band shows the local Docker Compose runtime: Browser → Traefik → FastAPI + React SPA → PostgreSQL 18; Local Update pulls the published image and updates the stack manually from pi.")

# ---------------- Slide 7 — Portability ----------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
header(s, "PORTABILITY", "Portable across public clouds", "Same containers and PostgreSQL; adapt the surrounding managed services.")
box(s, 0.7, 1.82, 11.93, 3.60, WHITE, line=BORDER, radius=0.06)
circle(s, 1.00, 2.12, 0.55, PALE_TEAL, text="1", text_color=TEAL_DARK, size=14)
text(s, 1.80, 2.14, 10.2, 0.45, [{"text": "Public cloud", "size": 22, "bold": True, "color": INK}])
items = [
    "Azure: Container Apps or AKS, plus Flexible Server",
    "AWS: ECS or EKS, plus RDS",
    "GCP: Cloud Run or GKE, plus Cloud SQL",
]
yy = 3.08
for it in items:
    circle(s, 1.42, yy + 0.08, 0.12, TEAL)
    text(s, 1.72, yy, 10.3, 0.45, [{"text": it, "size": 16, "color": MUTED}])
    yy += 0.70
footer(s, 7)
note(s, "4:10-5:00  Portability: containers and PostgreSQL anchor the core. On Azure that maps to Container Apps or AKS with Flexible Server; on AWS to ECS or EKS with RDS; on GCP to Cloud Run or GKE with Cloud SQL. Managed services reduce operations; a portable core reduces lock-in, so decide per workload.")

# ---------------- Slide 8 — Takeaways (dark) ----------------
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
text(s, 8.00, 2.45, 4.35, 1.9, [{"text": "A simple full stack app.\nA real agentic workflow.\nA judge gate that earns trust.", "size": 25, "font": "Cambria", "bold": True, "color": WHITE, "line_spacing": 1.08}])
text(s, 8.00, 4.75, 4.3, 0.8, [{"text": "Architecture stays portable; agents stay bounded; humans keep the keys.", "size": 14, "color": DARK_MUTED, "line_spacing": 1.08}])
text(s, 8.00, 5.80, 4.2, 0.3, [{"text": "Muzammil Iftikhar  ·  Systems Limited", "size": 11, "color": MINT}])
footer(s, 8, dark=True)
note(s, "5:00-6:00  Close with three takeaways: context beats prompts; visibility earns autonomy; automate the safe parts. Then the line: architecture stays portable, agents stay bounded, humans keep the keys. If asked about limits, say honestly: local Docker only; Redis, queue, HA and OpenTelemetry are narrative only, not built; minor code-level advisories are tracked as follow-ups; the CI judge is gated behind repository variables/secrets in this demo; dev secrets are local-only. Repo: github.com/muzammil-iftikhar/interview-assessment. Live: localhost:8000, kanban localhost:6420.")

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
