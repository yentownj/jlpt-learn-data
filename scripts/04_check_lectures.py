#!/usr/bin/env python3
"""
Daily YouTube embeddability & availability monitor for JCode Curated Open Lectures.
Checks every configured source video via YouTube oEmbed API.
If a video becomes unavailable or non-embeddable, marks status="disabled" gracefully.
"""
import json
import ssl
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LECTURES_DIR = ROOT / "data" / "lectures"
ctx = ssl.create_default_context()

def is_embeddable(vid: str) -> bool:
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "JCode-Lecture-Monitor/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            return resp.status == 200
    except Exception:
        return False

def main():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    changed = 0
    disabled_list = []
    checked = 0

    for path in sorted(LECTURES_DIR.glob("*.json")):
        if path.name == "index.json":
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        dirty = False
        for loc, src in (doc.get("sources") or {}).items():
            vid = src.get("video_id")
            if not vid:
                continue
            checked += 1
            ok = is_embeddable(vid)
            new_status = "active" if ok else "disabled"
            if src.get("status") != new_status:
                src["status"] = new_status
                dirty = True
                changed += 1
            src["last_checked_at"] = now_iso
            if not ok:
                disabled_list.append(f"{doc['slug']}[{loc}]:{vid}")
        if dirty:
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[monitor] checked={checked} status_changes={changed} disabled={len(disabled_list)}")
    if disabled_list:
        print("Disabled sources:", ", ".join(disabled_list))
    return 0

if __name__ == "__main__":
    sys.exit(main())
