"""Copy the media the site uses from a WordPress media export into public/media,
resized for the web. Writes data/media-manifest.json (original path -> optimized path).

Usage: python3 tools/optimize_media.py /path/to/extracted/media-export  used.txt
  used.txt = one original path per line, e.g. 2026/11/swap-roundtable.jpg
"""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC, USED = Path(sys.argv[1]), Path(sys.argv[2])
OUT = ROOT / "public" / "media"
LOGO_HINTS = ("trimmed", "logo", "tracy-pugh")
manifest = {}

def is_logo(p): return any(h in p for h in LOGO_HINTS)

for rel in USED.read_text().split():
    src = SRC / rel
    if not src.exists():
        print("missing", rel); continue
    ext = src.suffix.lower()
    if ext in (".png", ".jpg", ".jpeg"):
        im = Image.open(src)
        if is_logo(rel):                      # logos keep transparency
            im.thumbnail((600, 600))
            out_rel = rel
            (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
            im.save(OUT / out_rel, optimize=True)
        else:                                 # photos -> JPEG
            big = max(im.size) > 1200
            im.thumbnail((2000, 2000) if big else (800, 800))
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGB", im.size, (255, 255, 255))
                bg.paste(im, mask=im.split()[-1]); im = bg
            else:
                im = im.convert("RGB")
            out_rel = str(Path(rel).with_suffix(".jpg"))
            (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
            im.save(OUT / out_rel, "JPEG", quality=82, optimize=True, progressive=True)
    elif ext == ".gif":                       # keep GIF; also make a small MP4 for <video>
        out_rel = rel
        (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, OUT / out_rel)
        mp4 = OUT / Path(rel).with_suffix(".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-movflags", "+faststart",
                        "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", str(mp4)], check=True)
    else:
        out_rel = rel
        (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, OUT / out_rel)
    manifest[rel] = out_rel

(ROOT / "data" / "media-manifest.json").write_text(json.dumps(manifest, indent=1))
print("files:", len(manifest))
