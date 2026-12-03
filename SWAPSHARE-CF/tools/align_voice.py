"""Times every word of a voice clip's transcript against its audio, so the player lights words exactly as they're spoken.

Usage (run on your own computer or by Claude, not by Cloudflare):
    pip install pocketsphinx          # offline speech aligner, ships with an English model
    python3 tools/align_voice.py sarah-stanlick

Reads the clip's audio (public + "audio" path in data/voices.json) and its lines, then writes back
each line's start time "t" and per-word start times "w". Needs ffmpeg on the PATH.
Names or rare words the aligner doesn't know go in EXTRA below as phonemes (CMU style).
"""
import json
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRA = {
    "stanlick": "S T AE N L IH K", "nonprofits": "N AA N P R AA F IH T S", "worcester": "W UH S T ER",
    "polytechnic": "P AA L IY T EH K N IH K", "audacious": "AO D EY SH AH S", "equitable": "EH K W AH T AH B AH L",
    "systemic": "S IH S T EH M IH K", "mobilize": "M OW B AH L AY Z", "impactful": "IH M P AE K T F AH L",
}


def tokens(text):
    return re.sub(r"[^a-z' ]", " ", text.lower().replace("-", " ")).split()


def main(voice_id):
    from pocketsphinx import Decoder

    path = ROOT / "data/voices.json"
    data = json.loads(path.read_text())
    v = next(x for x in data if x["id"] == voice_id)
    words = [w for line in v["lines"] for w in tokens(line["text"])]

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "clip.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ROOT / "public" / v["audio"].lstrip("/")),
                        "-ac", "1", "-ar", "16000", str(wav)], check=True)
        dec = Decoder(samprate=16000, bestpath=False)
        for w in set(words):
            if dec.lookup_word(w) is None:
                if w not in EXTRA:
                    sys.exit(f'Unknown word "{w}": add its pronunciation to EXTRA in tools/align_voice.py')
                dec.add_word(w, EXTRA[w], False)
        dec.set_align_text(" ".join(words))
        with wave.open(str(wav), "rb") as f:
            audio = f.readframes(f.getnframes())
        dec.start_utt(); dec.process_raw(audio, full_utt=True); dec.end_utt()
        times = [round(s.start_frame / 100, 2) for s in dec.seg() if s.word not in ("<sil>", "<s>", "</s>", "(NULL)")]

    if len(times) != len(words):
        sys.exit(f"Aligned {len(times)} of {len(words)} words; check the transcript matches the audio.")
    i = 0
    for line in v["lines"]:
        ws = []
        for word in line["text"].split():
            ws.append(times[i]); i += len(tokens(word))
        line["t"], line["w"] = ws[0], ws
        print(f'{line["t"]:7.2f}  {line["text"][:60]}')
    text = json.dumps(data, indent=1, ensure_ascii=False)
    text = re.sub(r'"w": \[\s*([^\]]*?)\s*\]', lambda m: '"w": [' + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", text)
    path.write_text(text)
    print("Updated", path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sarah-stanlick")
