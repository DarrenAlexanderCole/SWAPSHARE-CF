"""'Hear from the team' voice player markup (styles: public/assets/voice.css, behavior: public/assets/voice.js).

Clips live in data/voices.json:
  id, name, role, photo (media path), audio (site URL), duration (seconds), title,
  lines: [{t: start seconds, text: sentence, w: start time of each word (optional), para: true on the first line of a new paragraph}]
  Word times come from aligning the transcript to the audio (see tools/align_voice.py).
"""
import json
import html

ICON_PLAY = '<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
ICON_PAUSE = '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>'
ICON_SOUND = ('<svg class="i-on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/></svg>'
              '<svg class="i-off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M17 9l5 6M22 9l-5 6"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def render(voice_id, root, media):
    """root: project folder (Path); media: function turning a media path into a site URL."""
    v = next(x for x in json.loads((root / "data/voices.json").read_text()) if x["id"] == voice_id)
    mins, secs = divmod(int(round(v["duration"])), 60)

    paras, cur = [], []
    for line in v["lines"]:
        if line.get("para") and cur:
            paras.append(cur)
            cur = []
        wt = f' data-w="{",".join(str(x) for x in line["w"])}"' if line.get("w") else ""
        cur.append(f'<button type="button" data-t="{line["t"]}"{wt}>{esc(line["text"])}</button>')
    if cur:
        paras.append(cur)
    transcript = "".join("<p>" + " ".join(p) + "</p>" for p in paras)

    return f"""<section class="section voice-sec">
  <div class="wrap voice reveal" data-voice="{esc(v["id"])}">
    <div class="v-intro">
      <p class="eyebrow">Hear from the team</p>
      <h2>{esc(v["title"])}</h2>
      <p class="v-who"><b>{esc(v["name"])}</b><span>{esc(v["role"])}</span></p>
      <div class="v-controls">
        <button class="v-play" type="button" aria-label="Play" aria-pressed="false">{ICON_PLAY}{ICON_PAUSE}</button>
        <div class="v-bar"><input class="v-seek" type="range" min="0" max="{v["duration"]}" step="0.1" value="0" aria-label="Seek"><span class="v-time">0:00 / {mins}:{secs:02d}</span></div>
        <button class="v-mute" type="button" aria-pressed="false" aria-label="Turn sound off">{ICON_SOUND}</button>
      </div>
    </div>
    <div class="vz"><canvas class="vz-canvas" aria-hidden="true"></canvas><div class="vz-face"><img src="{media(v["photo"])}" alt="Photo of {esc(v["name"])}"></div></div>
    <div class="v-now" aria-hidden="true">
      <p class="v-now-label">Press play to hear {esc(v["name"].split()[0])}</p>
      <p class="v-now-text">{esc(v["lines"][0]["text"])}</p>
    </div>
    <div class="v-full">
      <div class="v-full-head"><p class="eyebrow">Full transcript</p><button class="v-tx-toggle" type="button" aria-expanded="false" aria-controls="tx-{esc(v["id"])}">Show transcript</button></div>
      <div class="v-tx" id="tx-{esc(v["id"])}" aria-label="Transcript" hidden>{transcript}</div>
      <p class="v-note" hidden>Select any sentence to hear it.</p>
    </div>
    <audio src="{esc(v["audio"])}" preload="metadata"></audio>
  </div>
</section>"""
