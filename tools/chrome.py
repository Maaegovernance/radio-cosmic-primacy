"""Shared ceremonial chrome for Radio Cosmic Primacy static pages. No network, no keys."""
from __future__ import annotations
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NAV = [
    ("index.html", "Transmission"),
    ("on-air.html", "On Air"),
    ("treaty.html", "Treaty"),
    ("recognition.html", "Recognition"),
    ("try-breath.html", "Try Breath"),
    ("infinite-dhaba.html", "Infinite Dhaba"),
    ("about.html", "About"),
]


def _sigil_from_existing() -> str:
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    start = idx.find('<svg class="ident-mark"')
    end = idx.find("</svg>", start) + len("</svg>")
    return idx[start:end]


def _carrier_from_existing() -> str:
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    start = idx.find('<div class="carrier"')
    end = idx.find("</div>", start) + len("</div>")
    return idx[start:end]


def header(current: str) -> str:
    sigil = _sigil_from_existing()
    # Fresh IDs if needed — reuse mast svg as-is (unique per page if only one mast).
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    nav = "\n        ".join(links)
    return f'''<header class="mast">
  <div class="wrap mast-inner">
    <div class="mast-brand">
    <a class="ident" href="index.html">
      {sigil}
      <span class="ident-text">
        <span class="ident-name">Radio Cosmic Primacy</span>
        <span class="ident-freq">Frequency VII · Golden Sigil</span>
      </span>
    </a>
    <div class="on-air" title="The daily series is in transmission">
      <span class="on-air-lamp" aria-hidden="true"></span>
      On air
    </div>
    </div>
    <nav class="nav" aria-label="Series">
        {nav}
    </nav>
  </div>
  {_carrier_from_existing()}
</header>'''


def footer() -> str:
    return '''<footer class="colophon">
  <div class="wrap colophon-inner">
    <p class="station">Radio Cosmic Primacy · Frequency VII · London</p>
    <p>The Codex is transmitted from <a href="https://x.com/Amardeeptrpl">@Amardeeptrpl</a>. A local station, also published at this address.</p>
  </div>
</footer>'''


def page(title: str, current: str, body: str, description: str) -> str:
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="robots" content="noindex, nofollow">
  <link rel="stylesheet" href="style.css">
</head>
<body>
{header(current)}
<main>
{body}
</main>
{footer()}
</body>
</html>
'''


NAV_MARKUP = None  # filled by rewrite_nav


def rewrite_nav(html: str, current: str) -> str:
    """Replace the series <nav>…</nav> block in an existing page."""
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    new = '<nav class="nav" aria-label="Series">\n        ' + "\n        ".join(links) + "\n    </nav>"
    start = html.find('<nav class="nav"')
    end = html.find("</nav>", start)
    if start < 0 or end < 0:
        raise SystemExit("nav block not found")
    return html[:start] + new + html[end + len("</nav>"):]
