#!/usr/bin/env python3
"""Builds README.md and everything in assets/ for the GitHub profile.

Run from anywhere:  python3 scripts/build_readme.py

To add or remove a tool, edit STACK below and run the script again.
A tool is (label, brand colour, icon). The icon is a key in icons.json,
a key in GLYPHS, or None for a letter tile. CORE picks the tools that are
always visible as chips; the folded "Full toolbox" lists every tool as text.

Every chip is written twice (dark and light) and the README uses <picture>
so each visitor gets the one that matches their GitHub theme. The banner,
link buttons and card tiles are navy in both themes.
"""
import json
import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

ICONS = json.loads((HERE / "icons.json").read_text())
METRICS = json.loads((HERE / "metrics.json").read_text())

# ── Brand palette (matches ghufranbarcha.me) ────────────────────────────────
INK_DEEP = "#0b1626"
INK = "#101f33"
GOLD = "#d9a13b"
PAPER = "#faf7f2"
MUTED = "#8fa0b6"

# Chip, button and tile surfaces per GitHub theme
THEMES = {
    "dark": {"fill": "#0f1b2d", "stroke": "#2a3b55", "text": "#e9eef5"},
    "light": {"fill": "#ffffff", "stroke": "#d1d9e0", "text": "#101f33"},
}

# True shows the two folded sections expanded when the page loads.
OPEN_BY_DEFAULT = False

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',Times,serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

# ── Links ───────────────────────────────────────────────────────────────────
SITE = "https://ghufranbarcha.me"
UPWORK = "https://www.upwork.com/freelancers/~01f8186f2b1502b069"
FIVERR = "https://www.fiverr.com/ghufran_barcha"
N8N_REPO = "https://github.com/GhufranBarcha/n8n_ai_agents"

# ── Hand-drawn glyphs on a 24x24 grid, for things icons.json does not have ──
GLYPHS = {
    # three rising arrows
    "ghl": (
        '<path d="M5 6.5 9 11H6.6v7.5H3.4V11H1z" fill="#FFBC00"/>'
        '<path d="M12 3.5 16 8h-2.4v10.5h-3.2V8H8z" fill="#188BF6"/>'
        '<path d="M19 6.5 23 11h-2.4v7.5h-3.2V11H15z" fill="#37CA37"/>'
    ),
    "voice": (
        '<g fill="{c}"><rect x="2" y="9.5" width="2.6" height="5" rx="1.3"/>'
        '<rect x="6.4" y="6" width="2.6" height="12" rx="1.3"/>'
        '<rect x="10.7" y="2.5" width="2.6" height="19" rx="1.3"/>'
        '<rect x="15" y="6" width="2.6" height="12" rx="1.3"/>'
        '<rect x="19.4" y="9.5" width="2.6" height="5" rx="1.3"/></g>'
    ),
    "globe": (
        '<g fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round">'
        '<circle cx="12" cy="12" r="9.2"/><path d="M2.8 12h18.4"/>'
        '<path d="M12 2.8c3 3 3 15.4 0 18.4M12 2.8c-3 3-3 15.4 0 18.4"/></g>'
    ),
    "video": (
        '<rect x="2" y="4.5" width="20" height="15" rx="3.5" fill="none" stroke="{c}" stroke-width="1.8"/>'
        '<path d="M10 8.8v6.4l5.4-3.2z" fill="{c}"/>'
    ),
    "trigger": '<path d="M13.2 2 4.5 13.4h5.9L9.3 22l9.2-12h-6.2z" fill="{c}"/>',
    "pulse": (
        '<path d="M2 12.5h4.6l2.6-6.5 4.2 12.5 2.6-6H22" fill="none" stroke="{c}" stroke-width="2.2" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    ),
    "gauge": (
        '<path d="M3.5 17.5a8.5 8.5 0 1 1 17 0" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M12 17.5l4.2-6.2" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>'
        '<circle cx="12" cy="17.5" r="1.9" fill="{c}"/>'
    ),
}

# ── The stack: (label, brand colour, icon) ──────────────────────────────────
STACK = [
    ("Automation & CRM", [
        ("n8n", "EA4B71", "n8n"),
        ("GoHighLevel", "188BF6", "ghl"),
        ("Make", "6D00CC", "make"),
        ("Zapier", "FF4F00", "zapier"),
        ("Google Apps Script", "4285F4", "googleappsscript"),
    ]),
    ("Business apps", [
        ("Airtable", "18BFFF", "airtable"),
        ("Google Sheets", "34A853", "googlesheets"),
        ("Notion", "FFFFFF", "notion"),
        ("Gmail", "EA4335", "gmail"),
        ("Google Calendar", "4285F4", "googlecalendar"),
        ("Slack", "E01E5A", "slack"),
        ("Telegram", "26A5E4", "telegram"),
        ("WhatsApp Business", "25D366", "whatsapp"),
        ("Calendly", "006BFF", "calendly"),
        ("Stripe", "635BFF", "stripe"),
        ("Instantly", "3B82F6", None),
        ("Apollo.io", "FFD400", None),
        ("Resend", "FFFFFF", "resend"),
    ]),
    ("AI agents & LLMs", [
        ("Claude", "D97757", "claude"),
        ("OpenAI", "FFFFFF", "openai"),
        ("Gemini", "8E75B2", "googlegemini"),
        ("Azure OpenAI", "0078D4", "azure"),
        ("Groq", "F55036", None),
        ("OpenRouter", "6566F1", "openrouter"),
        ("Ollama", "FFFFFF", "ollama"),
        ("Perplexity", "1FB8CD", "perplexity"),
        ("LangChain", "7FC8A9", "langchain"),
        ("LangGraph", "7FC8A9", "langgraph"),
        ("LangSmith", "7FC8A9", "langchain"),
        ("MCP", "FFFFFF", "modelcontextprotocol"),
    ]),
    ("Voice AI", [
        ("Vapi", "5DFECA", None),
        ("Retell AI", "7C5CFF", None),
        ("ElevenLabs", "FFFFFF", "elevenlabs"),
        ("Twilio", "F22F46", "twilio"),
        ("Deepgram", "13EF93", "deepgram"),
        ("LiveKit", "1FD5F9", "livekit"),
    ]),
    ("RAG & vector search", [
        ("Pinecone", "3B82F6", None),
        ("Qdrant", "DC244C", "qdrant"),
        ("pgvector", "4169E1", "postgresql"),
        ("Chroma", "FF6446", None),
    ]),
    ("Generative media", [
        ("Veo 3.1", "4285F4", "google"),
        ("Seedance", "3C8CFF", "bytedance"),
        ("Kling", "FFFFFF", None),
        ("Nano Banana", "FBBC04", "googlegemini"),
        ("Suno", "FFFFFF", "suno"),
        ("HeyGen", "7559FF", None),
        ("Kie.ai", "22D3EE", None),
        ("fal.ai", "A78BFA", None),
        ("FFmpeg", "3FB950", "ffmpeg"),
        ("Cloudinary", "3448C5", "cloudinary"),
        ("Blotato", "38BDF8", None),
    ]),
    ("Scraping & browsers", [
        ("Playwright", "2EAD33", "playwright"),
        ("Selenium", "43B02A", "selenium"),
        ("Browser Use", "FF7A1A", None),
        ("Apify", "97D700", None),
        ("Firecrawl", "FA5D19", None),
    ]),
    ("Languages", [
        ("Python", "4B8BBE", "python"),
        ("TypeScript", "3178C6", "typescript"),
        ("JavaScript", "F7DF1E", "javascript"),
        ("Bash", "4EAA25", "gnubash"),
        ("C++", "00599C", "cplusplus"),
        ("HTML5", "E34F26", "html5"),
        ("CSS3", "663399", "css"),
    ]),
    ("Apps & databases", [
        ("FastAPI", "009688", "fastapi"),
        ("Flask", "FFFFFF", "flask"),
        ("Node.js", "5FA04E", "nodedotjs"),
        ("Next.js", "FFFFFF", "nextdotjs"),
        ("React", "61DAFB", "react"),
        ("Tailwind CSS", "06B6D4", "tailwindcss"),
        ("Streamlit", "FF4B4B", "streamlit"),
        ("Gradio", "F97316", "gradio"),
        ("Supabase", "3FCF8E", "supabase"),
        ("PostgreSQL", "4169E1", "postgresql"),
        ("MySQL", "4479A1", "mysql"),
        ("SQLite", "0F80CC", "sqlite"),
        ("Redis", "FF4438", "redis"),
        ("Firebase", "FFCA28", "firebase"),
        ("Sanity CMS", "F36458", "sanity"),
    ]),
    ("Machine learning", [
        ("PyTorch", "EE4C2C", "pytorch"),
        ("TensorFlow", "FF6F00", "tensorflow"),
        ("Keras", "D00000", "keras"),
        ("scikit-learn", "F7931E", "scikitlearn"),
        ("OpenCV", "5C3EE8", "opencv"),
        ("YOLO", "6C8CFF", "ultralytics"),
        ("Hugging Face", "FFD21E", "huggingface"),
        ("Pandas", "E70488", "pandas"),
        ("NumPy", "4DABCF", "numpy"),
        ("SciPy", "8CAAE6", "scipy"),
        ("Matplotlib", "4C9BD6", None),
        ("Seaborn", "7DB0BC", None),
        ("Plotly", "7A76FF", "plotly"),
        ("MLflow", "0194E2", "mlflow"),
        ("Jupyter", "F37626", "jupyter"),
    ]),
    ("Cloud & DevOps", [
        ("AWS", "FF9900", "aws"),
        ("Google Cloud", "4285F4", "googlecloud"),
        ("Azure", "0078D4", "azure"),
        ("Oracle Cloud", "F80000", "oracle"),
        ("DigitalOcean", "0080FF", "digitalocean"),
        ("Hetzner", "D50C2D", "hetzner"),
        ("Heroku", "430098", "heroku"),
        ("Vercel", "FFFFFF", "vercel"),
        ("Cloudflare Workers", "F38020", "cloudflareworkers"),
        ("Docker", "2496ED", "docker"),
        ("GitHub Actions", "2088FF", "githubactions"),
        ("Jenkins", "D24939", "jenkins"),
        ("Terraform", "844FBA", "terraform"),
        ("Nginx", "009639", "nginx"),
        ("Linux", "FCC624", "linux"),
        ("Git", "F05032", "git"),
        ("GitHub", "FFFFFF", "github"),
        ("ngrok", "FFFFFF", "ngrok"),
        ("Grafana", "F46800", "grafana"),
        ("Prometheus", "E6522C", "prometheus"),
        ("Loki", "FFC233", "grafana"),
    ]),
    ("AI coding tools", [
        ("Claude Code", "D97757", "claudecode"),
        ("Codex", "FFFFFF", "codex"),
        ("Cursor", "FFFFFF", "cursor"),
        ("Lovable", "FF6B8B", None),
        ("OpenClaw", "EF4444", None),
    ]),
]

# ── "What I handle end to end" cards: (tile icon, colour, title, text) ──────
CARDS = [
    ("n8n", "EA4B71", "n8n",
     "Self-hosted setup on Docker (Oracle ARM, DigitalOcean, Heroku), AI agents with tools and memory, "
     "RAG and MCP workflows, sub-workflows, retries, error alerts and automated backups. "
     f'My open-source workflow library: <a href="{N8N_REPO}">n8n_ai_agents</a>.'),
    ("ghl", "188BF6", "GoHighLevel",
     "Sub-accounts, forms, workflows with inbound and outbound webhooks, contacts, calendars and "
     "appointments, conversations, and LeadConnector API bridges that tie GHL into n8n, voice agents "
     "and custom backends."),
    ("voice", "5DFECA", "Voice agents",
     "Vapi and Retell receptionists on Twilio numbers with ElevenLabs voices: call flows, tool calls, "
     "transfers, SMS follow-ups, calendar booking and CRM sync."),
    ("claude", "D97757", "AI agents & RAG",
     "LangGraph and LangChain agents, custom MCP servers, Claude and OpenAI models, vector search on "
     "Pinecone, Qdrant and pgvector, and fully local setups with Ollama."),
    ("video", "D9A13B", "Content pipelines",
     "Sheet-driven video generation with Veo, Seedance and Kling through Kie.ai and fal.ai, FFmpeg "
     "assembly, and auto-posting to YouTube, TikTok and Instagram."),
    ("docker", "2496ED", "Apps & deployment",
     "Next.js and Supabase frontends, FastAPI backends, Stripe billing, Playwright automation, Docker, "
     "CI/CD with GitHub Actions, and hosting on AWS, DigitalOcean, Hetzner, Vercel or Cloudflare."),
]

# ── Selected work: (tile icon, colour, title, link, link label, text, tags) ─
PROJECTS = [
    ("pulse", "F43F5E", "PatientPulseAI", "https://demo.patientpulseai.com", "Live demo",
     "Patient intake agent for clinics. It collects history by text or voice in the patient's own language "
     "and sends a PDF summary to clinician and patient.",
     ["Next.js", "Supabase", "Stripe", "n8n"]),
    ("n8n", "EA4B71", "n8n AI Agents", N8N_REPO, "Repository",
     "My open-source library of 30+ n8n agent workflows: RAG, MCP, voice, video and outreach pipelines. "
     "100+ stars on GitHub.",
     ["n8n", "MCP", "RAG"]),
    ("voice", "5DFECA", "Dial a Genie", "https://dialagenie.com", "Live site",
     "A 24/7 AI receptionist that answers calls, transfers to a person, texts back and syncs the calendar.",
     ["Vapi", "n8n", "Next.js"]),
    ("gauge", "D9A13B", "PromptCostLab", "https://promptcostlab.com", "Live site",
     "Free token counter and cost calculator for 38 LLMs from 14 providers. Everything runs in the browser.",
     ["TypeScript", "Cloudflare Workers"]),
]

# ── Tools shown without expanding anything (labels from STACK) ──────────────
CORE = [
    "n8n", "GoHighLevel", "Make", "Zapier",
    "Claude", "OpenAI", "LangGraph", "LangChain", "MCP",
    "Vapi", "Retell AI", "Twilio", "ElevenLabs",
    "Pinecone", "Qdrant", "Supabase",
    "Python", "TypeScript", "FastAPI", "Next.js", "Playwright",
    "Docker", "AWS", "GitHub Actions",
]

# ── Link buttons: (label, href, icon, primary?) ─────────────────────────────
# Website and marketplace profiles only. Direct contact links (email, LinkedIn, booking
# page) are left off this page on purpose, so do not add them back without asking.
BUTTONS = [
    ("Website", SITE, "globe", False),
    ("Upwork", UPWORK, "upwork", False),
    ("Fiverr", FIVERR, "fiverr", False),
]

SNAKE = """<!-- <div align="center> -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/GhufranBarcha/ghufranbarcha/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/GhufranBarcha/ghufranbarcha/output/github-snake.svg" />
  <img alt="github-snake" src="https://raw.githubusercontent.com/ghufranbarcha/GhufranBarcha/output/github-snake.svg" />
</picture>

<!-- </div> -->
"""


# ── Helpers ─────────────────────────────────────────────────────────────────
def slug(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower().replace("+", "p")).strip("-")


def text_width(text, size, weight="bold"):
    table = METRICS[weight]
    return sum(table.get(ch, 600) for ch in text) * size / 1000


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _lum(hex_color):
    chans = []
    for c in _rgb(hex_color):
        v = c / 255
        chans.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * chans[0] + 0.7152 * chans[1] + 0.0722 * chans[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def legible(color, background, minimum):
    """Shift a brand colour until it reads on the background, keeping its hue.

    Lightens on dark backgrounds and darkens on light ones.
    """
    rgb = _rgb(color)
    lighten = _lum(background) < 0.4
    for _ in range(60):
        current = "#%02x%02x%02x" % tuple(rgb)
        if contrast(current, background) >= minimum:
            return current
        if lighten:
            rgb = [min(255, round(c + (255 - c) * 0.08)) for c in rgb]
        else:
            rgb = [max(0, round(c * 0.92)) for c in rgb]
    return "#%02x%02x%02x" % tuple(rgb)


def icon_markup(icon, color, x, y, size, label=""):
    """SVG for one icon drawn in a size x size box at (x, y)."""
    scale = size / 24
    open_g = f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.4f})">'
    if icon in GLYPHS:
        return open_g + GLYPHS[icon].replace("{c}", color) + "</g>"
    if icon in ICONS:
        return open_g + f'<path d="{ICONS[icon]}" fill="{color}"/></g>'
    # letter tile
    letter = next((ch for ch in label if ch.isalnum()), "?").upper()
    ink = INK_DEEP if _lum(color) > 0.35 else "#ffffff"
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size}" height="{size}" rx="{size * 0.27:.2f}" fill="{color}"/>'
        f'<text x="{x + size / 2:.2f}" y="{y + size * 0.74:.2f}" text-anchor="middle" '
        f'font-family="{SANS}" font-size="{size * 0.68:.2f}" font-weight="800" fill="{ink}">{letter}</text>'
    )


def icon_color(icon, brand, theme):
    """Colour for an icon (or letter tile) on the chip surface of a theme."""
    surface = THEMES[theme]["fill"]
    brand = "#" + brand.lstrip("#")
    r, g, b = _rgb(brand)
    if max(r, g, b) - min(r, g, b) < 24:  # black, white or grey logo
        return THEMES[theme]["text"]
    if icon in ICONS or icon in GLYPHS:
        return legible(brand, surface, 5.0 if theme == "dark" else 4.0)
    return legible(brand, surface, 1.9)  # letter tile only has to stand off the chip


def pill(label, color, icon, theme, *, height=30, font=12.5, icon_size=14, pad=10, gap=7,
         margin_x=2, margin_y=3, primary=False, radius=8):
    """One rounded chip (or button) as a standalone SVG. Returns (svg, width, height)."""
    palette = THEMES[theme]
    tw = round(text_width(label, font) * 0.97, 1)
    width = margin_x * 2 + pad + icon_size + gap + tw + pad + 1
    total_h = height + margin_y * 2
    if primary:
        fill, stroke, ink, mark = GOLD, "#e8b85a", INK_DEEP, INK_DEEP
    else:
        fill, stroke, ink = palette["fill"], palette["stroke"], palette["text"]
        mark = icon_color(icon, color, theme)
    ix, iy = margin_x + pad, margin_y + (height - icon_size) / 2
    tx = ix + icon_size + gap
    ty = margin_y + height / 2 + font * 0.355
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{total_h}" '
        f'viewBox="0 0 {width:.0f} {total_h}" role="img" aria-label="{escape(label)}">'
        f'<title>{escape(label)}</title>'
        f'<rect x="{margin_x + 0.5}" y="{margin_y + 0.5}" width="{width - margin_x * 2 - 1:.0f}" '
        f'height="{height - 1}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'
        + icon_markup(icon, mark, ix, iy, icon_size, label)
        + f'<text x="{tx:.1f}" y="{ty:.1f}" font-family="{SANS}" font-size="{font}" font-weight="600" '
          f'fill="{ink}" textLength="{tw}" lengthAdjust="spacingAndGlyphs">{escape(label)}</text>'
        "</svg>\n"
    )
    return svg, round(width), total_h


def tile(icon, color, theme, size=44):
    """Square icon tile used on the cards."""
    palette = THEMES[theme]
    inner = size * 0.5
    off = (size - inner) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        f'role="img" aria-hidden="true">'
        f'<rect x="0.5" y="0.5" width="{size - 1}" height="{size - 1}" rx="{size * 0.27:.1f}" '
        f'fill="{palette["fill"]}" stroke="{palette["stroke"]}"/>'
        + icon_markup(icon, icon_color(icon, color, theme), off, off, inner)
        + "</svg>\n"
    )


def themed(folder, name, make):
    """Write the dark and light version of one asset; `make(theme)` returns its SVG."""
    for theme in THEMES:
        (ASSETS / folder / f"{name}-{theme}.svg").write_text(make(theme))


def picture(folder, name, alt, attrs):
    """<picture> that follows the viewer's GitHub theme."""
    base = f"assets/{folder}/{name}"
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg" />'
        f'<source media="(prefers-color-scheme: light)" srcset="{base}-light.svg" />'
        f'<img src="{base}-light.svg" alt="{escape(alt)}" {attrs} /></picture>'
    )


def hero():
    W, H = 1200, 420
    node_fill, node_stroke, wire = "#14263d", "#2b4263", "#3a557c"

    def node(x, y, icon, color, label, accent=False):
        size = 64
        stroke = GOLD if accent else node_stroke
        glow = (
            f'<rect x="{x - 10}" y="{y - 10}" width="{size + 20}" height="{size + 20}" rx="26" fill="{GOLD}" '
            f'opacity="0.16" filter="url(#blur)"><animate attributeName="opacity" values="0.10;0.26;0.10" '
            f'dur="3.6s" repeatCount="indefinite"/></rect>' if accent else ""
        )
        return (
            glow
            + f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="18" fill="{node_fill}" '
              f'stroke="{stroke}" stroke-width="1.5"/>'
            + icon_markup(icon, legible("#" + color, node_fill, 5.0), x + 17, y + 17, 30)
            + f'<text x="{x + size / 2}" y="{y + size + 21}" text-anchor="middle" font-family="{SANS}" '
              f'font-size="15" font-weight="500" fill="#a9b7c9">{escape(label)}</text>'
        )

    wires = [
        ("w0", "M774 196H812"),
        ("w1", "M876 196H936"),
        ("w2", "M1000 196C1042 196 1030 84 1072 84"),
        ("w3", "M1000 196H1072"),
        ("w4", "M1000 196C1042 196 1030 308 1072 308"),
    ]
    wire_svg = "".join(
        f'<path id="{wid}" class="flow" d="{d}" fill="none" stroke="{wire}" stroke-width="2" '
        f'stroke-linecap="round" stroke-dasharray="3 8"/>' for wid, d in wires
    )
    pulses = "".join(
        # Hidden until its motion starts: a dot waiting on its delay would sit at 0,0 (the banner's corner).
        f'<circle class="pulse" r="3.6" fill="{GOLD}" opacity="0">'
        f'<set attributeName="opacity" to="1" begin="{begin}s" fill="freeze"/>'
        f'<animateMotion dur="{dur}s" begin="{begin}s" '
        f'repeatCount="indefinite"><mpath href="#{wid}"/></animateMotion></circle>'
        for wid, dur, begin in [("w0", 1.6, 0), ("w1", 1.6, 0.5), ("w2", 2.2, 1.0), ("w3", 1.8, 1.3), ("w4", 2.2, 1.6)]
    )
    tagline_w = 232
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="hero-title hero-desc">
<title id="hero-title">Ghufran Barcha, AI Engineer and AI Automation Engineer</title>
<desc id="hero-desc">Your team is doing work a system should do. I build the system. A workflow diagram shows a trigger flowing through n8n into an AI agent that feeds a CRM, a voice line and a database.</desc>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK_DEEP}"/><stop offset="1" stop-color="#14273f"/></linearGradient>
<radialGradient id="glow" cx="0.84" cy="0.12" r="0.62"><stop offset="0" stop-color="{GOLD}" stop-opacity="0.20"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx="0.05" cy="1" r="0.55"><stop offset="0" stop-color="#2f6fd0" stop-opacity="0.16"/><stop offset="1" stop-color="#2f6fd0" stop-opacity="0"/></radialGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0.75"/><stop offset="0.4" stop-color="#2a3b55"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0.35"/></linearGradient>
<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#ffffff" fill-opacity="0.055"/></pattern>
<clipPath id="clip"><rect width="{W}" height="{H}" rx="28"/></clipPath>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
<style>
.flow{{animation:dash 1.1s linear infinite}}
.rule{{stroke-dasharray:{tagline_w + 8};stroke-dashoffset:{tagline_w + 8};animation:draw 1.4s 0.5s ease-out forwards}}
@keyframes dash{{to{{stroke-dashoffset:-22}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.flow{{animation:none}}.rule{{animation:none;stroke-dashoffset:0}}.pulse{{display:none}}}}
</style>
</defs>
<g clip-path="url(#clip)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<rect width="{W}" height="{H}" fill="url(#glow2)"/>
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="27.25" fill="none" stroke="url(#edge)" stroke-width="1.5"/>

<rect x="72" y="83" width="40" height="2" rx="1" fill="{GOLD}"/>
<text x="128" y="90" font-family="{MONO}" font-size="16" font-weight="600" letter-spacing="2.6" fill="{GOLD}">AI ENGINEER · AI AUTOMATION ENGINEER</text>
<text x="70" y="182" font-family="{SERIF}" font-size="78" font-weight="700" letter-spacing="-1" fill="{PAPER}">Ghufran Barcha</text>
<text x="72" y="238" font-family="{SANS}" font-size="26" fill="#b7c3d4">Your team is doing work a system should do.</text>
<text x="72" y="276" font-family="{SANS}" font-size="26" font-weight="600" fill="{PAPER}" textLength="{tagline_w}" lengthAdjust="spacingAndGlyphs">I build the system.</text>
<path class="rule" d="M72 288H{72 + tagline_w}" stroke="{GOLD}" stroke-width="3.5" stroke-linecap="round" fill="none"/>
<path d="M72 322H672" stroke="#ffffff" stroke-opacity="0.09"/>
<text x="72" y="354" font-family="{MONO}" font-size="14.5" fill="{MUTED}">120+ jobs delivered  ·  n8n Certified L1 + L2  ·  Top Rated Plus on Upwork</text>

{wire_svg}
{pulses}
<circle cx="762" cy="196" r="11" fill="{node_fill}" stroke="{GOLD}" stroke-width="1.5"/>
{icon_markup("trigger", GOLD, 755, 189, 14)}
{node(812, 164, "n8n", "EA4B71", "n8n")}
{node(936, 164, "claude", "D97757", "AI agent", accent=True)}
{node(1072, 52, "ghl", "188BF6", "CRM")}
{node(1072, 164, "voice", "5DFECA", "Voice")}
{node(1072, 276, "supabase", "3FCF8E", "Data")}
</svg>
'''


def chip(label, color, icon):
    """Write one tool chip in both themes and return its README markup."""
    name = slug(label)
    themed("chips", name, lambda theme: pill(label, color, icon, theme)[0])
    return picture("chips", name, label, 'height="36"')


def card_heading(name, icon, color, title_html):
    """Card title with its icon tile. Tiles stay navy in both themes, like small app icons."""
    (ASSETS / "tiles" / f"{name}.svg").write_text(tile(icon, color, "dark"))
    mark = f'<img src="assets/tiles/{name}.svg" width="32" height="32" alt="" align="absmiddle" />'
    return f"      <h3>{mark}&nbsp;&nbsp;{title_html}</h3>"


def build():
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    for sub in ("chips", "buttons", "tiles"):
        (ASSETS / sub).mkdir(parents=True)
    (ASSETS / "hero.svg").write_text(hero())

    tools = [tool for _, group in STACK for tool in group]
    by_label = {tool[0]: tool for tool in tools}
    missing = [label for label in CORE if label not in by_label]
    if missing:
        raise SystemExit(f"CORE names tools that are not in STACK: {missing}")
    fold = " open" if OPEN_BY_DEFAULT else ""

    out = []
    out.append('<p align="center">')
    out.append('  <img src="assets/hero.svg" width="100%" alt="Ghufran Barcha, AI Engineer and AI Automation '
               'Engineer. Your team is doing work a system should do. I build the system." />')
    out.append("</p>\n")

    # Link buttons. These stay dark in both themes and use a plain <img>: GitHub breaks
    # a <picture> that sits inside a link (the image drops out of the link and the
    # link ends up empty), so a linked image cannot switch with the theme.
    out.append('<p align="center">')
    for label, href, icon, primary in BUTTONS:
        name = slug(label)
        svg, _, height = pill(label, "FFFFFF", icon, "dark", height=36, font=13.5, icon_size=15, pad=12,
                              gap=8, margin_x=3, margin_y=3, primary=primary, radius=10)
        (ASSETS / "buttons" / f"{name}.svg").write_text(svg)
        out.append(f'  <a href="{href}"><img src="assets/buttons/{name}.svg" height="{height}" '
                   f'alt="{escape(label)}" /></a>')
    out.append("</p>\n")

    out.append(
        "I'm an **AI Engineer** and **AI Automation Engineer**. I build production AI agents and automation "
        "systems that connect CRMs, inboxes, documents, phone lines and internal tools, and I take each build "
        "from workflow design through deployment and monitoring. I started in machine learning and MLOps at "
        "[Axcelerate.ai](https://www.axcelerate.ai) and now work independently with clients in the US, Europe "
        "and New Zealand.\n"
    )

    # Selected work
    out.append("## Selected work\n")
    out.append("<table>")
    for i in range(0, len(PROJECTS), 2):
        out.append("  <tr>")
        for icon, color, title, href, link_label, text, tags in PROJECTS[i:i + 2]:
            out.append('    <td width="50%" valign="top">')
            out.append(card_heading("work-" + slug(title), icon, color, f'<a href="{href}">{escape(title)}</a>'))
            out.append(f"      <p>{text}</p>")
            tag_html = " ".join(f"<code>{escape(tag)}</code>" for tag in tags)
            out.append(f'      <p>{tag_html} &nbsp;·&nbsp; <a href="{href}">{link_label}</a></p>')
            out.append("    </td>")
        out.append("  </tr>")
    out.append("</table>\n")

    # Core stack: always visible
    out.append("## Core stack\n")
    out.append("<p>")
    for label in CORE:
        out.append("  " + chip(*by_label[label]))
    out.append("</p>\n")

    # What I handle end to end: folded
    out.append(f"<details{fold}>")
    out.append("<summary><b>What I handle end to end</b> &nbsp;·&nbsp; n8n, GoHighLevel, voice agents, "
               "AI agents, content pipelines, deployment</summary>")
    out.append("<br />\n")
    out.append("<table>")
    for i in range(0, len(CARDS), 2):
        out.append("  <tr>")
        for icon, color, title, text in CARDS[i:i + 2]:
            out.append('    <td width="50%" valign="top">')
            out.append(card_heading(slug(title), icon, color, escape(title)))
            out.append(f"      <p>{text}</p>")
            out.append("    </td>")
        out.append("  </tr>")
    out.append("</table>\n")
    out.append("</details>\n")

    # Full toolbox: folded
    out.append(f"<details{fold}>")
    out.append(f"<summary><b>Full toolbox</b> &nbsp;·&nbsp; all {len(tools)} tools in {len(STACK)} "
               "categories</summary>")
    out.append("<br />\n")
    out.append("<table>")
    for group, group_tools in STACK:
        out.append("  <tr>")
        out.append(f'    <th align="left" width="172">{escape(group)}</th>')
        out.append("    <td>")
        # Plain text pills, not images: the full list stays searchable, readable by
        # screen readers and adds no image requests to the page.
        out.append("      " + " ".join(f"<code>{escape(tool[0])}</code>" for tool in group_tools))
        out.append("    </td>")
        out.append("  </tr>")
    out.append("</table>\n")
    out.append("</details>\n")

    out.append("<br />\n")
    out.append(SNAKE)
    (ROOT / "README.md").write_text("\n".join(out))
    files = sum(1 for _ in ASSETS.rglob("*.svg"))
    print(f"README.md written: {len(CORE)} core tools shown, {len(tools)} in the full toolbox, "
          f"{len(PROJECTS)} projects, {len(CARDS)} cards, {files} SVG files")


if __name__ == "__main__":
    build()
