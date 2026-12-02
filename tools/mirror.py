#!/usr/bin/env python3
"""
Mirror @Amardeeptrpl's station posts into on-air.html.

This script reads a local JSON snapshot only. It does not call X, and it
does not contain or require API keys or tokens.

To refresh later:
  1. Fetch posts with the X connector (get_users_posts, user id 1927720930522128384).
  2. Write them into tools/posts-snapshot.json (same shape as the existing file:
     account, user_id, fetched_at, posts[].id/created_at/conversation_id/text/url/referenced/in_reply_to).
     Use note_tweet.text for any post longer than 280 characters.
  3. Run:  python3 tools/mirror.py

The On Air page includes original posts and replies in the station's own
threads. Replies to other accounts are omitted.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = Path(__file__).resolve().parent / "posts-snapshot.json"
OUT = ROOT / "on-air.html"
SELF_ID = "1927720930522128384"
LONDON = timezone(timedelta(hours=0), name="Europe/London")  # GMT in winter; BST is UTC+1

# Allow running as a module or as a script from tools/ or repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chrome import page  # noqa: E402


def london(dt_iso: str) -> str:
    # created_at is like 2026-12-02T10:23:16.000Z
    dt = datetime.fromisoformat(dt_iso.replace("Z", "+00:00")).astimezone(LONDON)
    return dt.strftime("%d.%m.%Y · %H:%M")


def london_now(iso: str | None = None) -> str:
    if iso:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(LONDON)
    else:
        dt = datetime.now(timezone.utc).astimezone(LONDON)
    return dt.strftime("%-d %B %Y, %H:%M")


def is_station_post(post: dict, own_ids: set[str]) -> bool:
    reply_to = post.get("in_reply_to")
    if not reply_to:
        return True
    # Series / self-replies: parent is also in this snapshot, or the conversation
    # is one of our own roots.
    if reply_to in own_ids:
        return True
    if post.get("conversation_id") in own_ids:
        return True
    return False


def load_snapshot(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def select_posts(snapshot: dict) -> list[dict]:
    posts = snapshot["posts"]
    own_ids = {p["id"] for p in posts}
    chosen = [p for p in posts if is_station_post(p, own_ids)]
    chosen.sort(key=lambda p: p["created_at"], reverse=True)
    return chosen


def render(snapshot: dict, mirrored_at: str) -> str:
    posts = select_posts(snapshot)
    cards = []
    for p in posts:
        when = london(p["created_at"])
        cards.append(
            f'''<article class="tx" id="p-{escape(p["id"])}">
  <div class="tx-meta"><time>{escape(when)} London</time><span class="mark">Mirrored</span> · <a href="{escape(p["url"])}">On X</a></div>
  <div class="verse">{escape(p["text"])}</div>
</article>'''
        )
    body = f'''
<header class="page-intro">
  <div class="wrap narrow">
    <p class="page-kicker">The carrier · a mirrored feed</p>
    <h1 class="page-title">On Air</h1>
    <p class="page-sub">The latest original posts and series replies from <a href="https://x.com/Amardeeptrpl">@Amardeeptrpl</a>. Replies to other accounts are not carried here.</p>
    <p class="section-meta mirrored-stamp">Last mirrored: {escape(mirrored_at)} London</p>
  </div>
</header>
<section class="section">
  <div class="wrap narrow">
    <div class="section-head">
      <h2 class="section-title">The feed</h2>
      <span class="section-meta">{len(posts)} transmissions</span>
    </div>
    {"".join(cards)}
  </div>
</section>
'''
    return page(
        "On Air — Radio Cosmic Primacy",
        "on-air.html",
        body,
        "A mirrored feed of the Sigil Codex Daily transmissions from @Amardeeptrpl.",
    )


def main() -> None:
    snap_path = SNAPSHOT
    if len(sys.argv) > 1:
        snap_path = Path(sys.argv[1])
    snapshot = load_snapshot(snap_path)
    # Prefer the snapshot's fetch time; otherwise the clock.
    mirrored_at = london_now(snapshot.get("fetched_at"))
    OUT.write_text(render(snapshot, mirrored_at), encoding="utf-8")
    n = len(select_posts(snapshot))
    print(f"Wrote {OUT} ({n} station posts). Last mirrored: {mirrored_at} London")


if __name__ == "__main__":
    main()
