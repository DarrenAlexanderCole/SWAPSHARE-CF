"""Old address /swap-simulator/ (Dec 2026 prototype): forwards to the Interactive page, where the simulator now lives."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "public"


def build(page, m, esc):
    d = OUT / "swap-simulator"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text("""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>SWAP Simulator</title>
<meta http-equiv="refresh" content="0; url=/interactive/#simulator"><link rel="canonical" href="/interactive/">
<script>location.replace("/interactive/#simulator" + location.search);</script></head>
<body><p>The SWAP Simulator has moved to <a href="/interactive/#simulator">the Interactive page</a>.</p></body></html>
""", encoding="utf-8")
