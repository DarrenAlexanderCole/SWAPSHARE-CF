"""Builds the static SWAP site into ../public.

Run:  python3 tools/build.py
Cloudflare runs this on every push (Build command: python3 tools/build.py),
so only source files need committing: this file, data/*.json and public/assets/*.
Edit page text here, people in data/team.json / data/partners.json,
the Media Center in data/feed.json, and voice clips in data/voices.json.
"""
import json
import html
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public"

# Media is self-hosted in public/media (same 2026/10, 2026/11 folders as WordPress).
# tools/optimize_media.py resizes the originals and writes media-manifest.json,
# which maps each original file name to its optimized file.
MEDIA = "/media"
WP_UPLOADS = "https://swapshare6.wordpress.com/wp-content/uploads"
_manifest_path = Path(__file__).resolve().parent.parent / "data" / "media-manifest.json"
MANIFEST = json.loads(_manifest_path.read_text()) if _manifest_path.exists() else {}
HUB = "https://swap-1.wpi.edu/"
JOIN = "mailto:rjeanhamlet@gmail.com"
GIVE = "https://www.paypal.com/us/fundraiser/charity/4835137"
INTERACTIVE = "https://darrenalexandercole.github.io/swapshare-interactive/"


def m(path, w=None):
    """Media URL for a file in the WordPress uploads layout, e.g. 2026/11/swap-roundtable.jpg.
    w is ignored for self-hosted media (images are pre-sized by optimize_media.py)."""
    if MEDIA.startswith("http"):
        return f"{MEDIA}/{path}" + (f"?w={w}" if w else "")
    return f"{MEDIA}/{MANIFEST.get(path, path)}"


def fix(url, w=None):
    """Turn a full WordPress media URL (from data/*.json) into a site media URL."""
    return m(url.replace(WP_UPLOADS + "/", ""), w)


def asset_v(name):
    """Short content hash for cache-busting, e.g. /assets/site.css?v=1a2b3c4d."""
    f = OUT / "assets" / name
    return hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else "1"


def esc(s):
    return html.escape(s, quote=True)


NAV = [("/", "Home"), ("/about/", "About"), ("/resources/", "Resources"),
       ("/team/", "Team"), ("/nonprofit-partners/", "Partners"), ("/media-center/", "Media"), ("/interactive/", "Interactive")]


def page(path, title, desc, body, og_image=None, css=(), js=()):
    current = ' aria-current="page"'
    links = "".join(
        f'<a href="{href}"{current if href == path else ""}>{label}</a>'
        for href, label in NAV)
    og = og_image or m("2026/11/swap-roundtable.jpg", 1200)
    extra_css = "".join(f'\n<link rel="stylesheet" href="/assets/{c}?v={asset_v(c)}">' for c in css)
    extra_js = "".join(f'\n<script src="/assets/{j}?v={asset_v(j)}" defer></script>' for j in js)
    full_title = "SWAP — " + title if title != "Home" else "SWAP — Sharing staff and resources between nonprofits"
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{og}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0f2a47">
<link rel="icon" href="{m('2026/10/swap-logo-trimmed.png', 64)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={asset_v('site.css')}">{extra_css}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <a class="brand" href="/"><img src="{m('2026/10/swap-logo-trimmed.png', 120)}" alt="" width="46" height="40">SWAPSHARE</a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav" aria-label="Menu">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
    <nav class="nav" id="nav" aria-label="Main">{links}<a class="btn btn-green" href="{HUB}">Launch SWAP</a></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <img src="{m('2026/10/swap-logo-trimmed.png', 220)}" alt="SWAP logo">
        <p>A community tool for sharing staff and resources between nonprofits.</p>
      </div>
      <div><h4>EXPLORE</h4><a href="/about/">About</a><a href="/resources/">Resources</a><a href="/team/">Team</a><a href="/nonprofit-partners/">Partners</a><a href="/media-center/">Media Center</a><a href="/interactive/">Interactive</a></div>
      <div><h4>GET INVOLVED</h4><a href="{HUB}">Launch SWAP Hub</a><a href="{JOIN}">Join the pilot</a><a href="{GIVE}">Support the Giving Fund</a></div>
      <div><h4>CONTACT</h4><p>Rita Hamlet<br>SWAP Project Coordinator</p><a href="mailto:rjeanhamlet@gmail.com">rjeanhamlet@gmail.com</a></div>
    </div>
    <p class="legal">© 2026 SWAP. A research collaboration of Worcester Polytechnic Institute and Rensselaer Polytechnic Institute, supported by the National Science Foundation.</p>
  </div>
</footer>
<dialog class="modal" id="modal" aria-label="Details"><button class="close" aria-label="Close">×</button><div class="slot"></div></dialog>
<dialog class="lightbox" id="lightbox"><img alt=""><p></p></dialog>
<script src="/assets/site.js?v={asset_v('site.js')}" defer></script>{extra_js}
</body>
</html>
"""
    target = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")


def hero(img, eyebrow, h1, lede, extra="", short=True):
    return f"""<section class="hero{' short' if short else ''}">
  <img class="bg" src="{img}" alt="" fetchpriority="high">
  <canvas class="net" data-tone="dark" aria-hidden="true"></canvas>
  <div class="wrap">
    <p class="eyebrow reveal">{eyebrow}</p>
    <h1 class="reveal d1">{h1}</h1>
    <p class="lede reveal d2">{lede}</p>
    {extra}
  </div>
</section>"""


def vimeo(vid, title):
    return (f'<div class="video"><iframe src="https://player.vimeo.com/video/{vid}?dnt=1&title=0&byline=0&portrait=0" '
            f'title="{esc(title)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe></div>')


def img(src, alt, cls="frame", zoom=False, style=""):
    z = " data-zoom" if zoom else ""
    st = f' style="{style}"' if style else ""
    return f'<figure class="{cls}"{z}{st}><img src="{src}" alt="{esc(alt)}" loading="lazy"></figure>'


def loop(gif_path, alt, style=""):
    """Looping muted video made from a GIF (much smaller than the GIF)."""
    mp4 = m(gif_path).rsplit(".", 1)[0] + ".mp4"
    st = f' style="{style}"' if style else ""
    return (f'<figure class="frame plain-img"{st}><video src="{mp4}" autoplay muted loop playsinline '
            f'aria-label="{esc(alt)}" style="width:100%;display:block"></video></figure>')


ICON_PLAY = '<svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
ICON_PAUSE = '<svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h4v14H7zM13 5h4v14h-4z"/></svg>'
ICON_SOUND = ('<svg class="i-on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/></svg>'
              '<svg class="i-off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<path d="M4 9v6h4l5 4V5L8 9H4z" fill="currentColor"/><path d="M17 9l5 6M22 9l-5 6"/></svg>')


def voice_section(voice_id):
    """'Hear from the team' player for one clip in data/voices.json (uses voice.css / voice.js)."""
    v = next(x for x in json.loads((ROOT / "data/voices.json").read_text()) if x["id"] == voice_id)
    mins, secs = divmod(int(round(v["duration"])), 60)
    lines = "".join(f'<li><button type="button" data-t="{l["t"]}">{esc(l["text"])}</button></li>' for l in v["lines"])
    return f"""<section class="section voice-sec">
  <div class="wrap voice reveal" data-voice="{v["id"]}">
    <div class="vz"><canvas class="vz-canvas" aria-hidden="true"></canvas><div class="vz-face"><img src="{m(v["photo"])}" alt="Photo of {esc(v["name"])}"></div></div>
    <div>
      <p class="eyebrow">Hear from the team</p>
      <h2>{esc(v["title"])}</h2>
      <p class="v-who"><b>{esc(v["name"])}</b> · {esc(v["role"])}</p>
      <div class="v-controls">
        <button class="v-play" type="button" aria-label="Play" aria-pressed="false">{ICON_PLAY}{ICON_PAUSE}</button>
        <div class="v-bar"><input class="v-seek" type="range" min="0" max="{v["duration"]}" step="0.1" value="0" aria-label="Seek"><span class="v-time">0:00 / {mins}:{secs:02d}</span></div>
        <button class="v-mute" type="button" aria-pressed="false" aria-label="Turn sound off">{ICON_SOUND}<span>Sound</span></button>
        <button class="v-tx-toggle" type="button" aria-expanded="true">Hide transcript</button>
      </div>
      <ol class="v-tx" aria-label="Transcript">{lines}</ol>
      <p class="v-note">Click any line to jump there.</p>
    </div>
    <audio src="{v["audio"]}" preload="metadata"></audio>
  </div>
</section>"""


# ------------------------------------------------------------------ HOME
def build_home():
    steps = [("Join", "Sign your nonprofit up for a SWAP cohort."),
             ("Offer", "Post the staff time, space, or items you can share."),
             ("Request", "Use credits to bid on the resources you need."),
             ("Match", "SWAP fairly matches offers with requests."),
             ("Share", "Exchange resources and grow your collective impact.")]
    steps_html = "".join(
        f'<div class="step reveal d{i % 5}"><div class="num">0{i + 1}</div><h3>{t}</h3><p>{d}</p></div>'
        for i, (t, d) in enumerate(steps))

    body = hero(
        m("2026/10/nonprofit-members-222.png", 2200), "Nonprofit resource sharing",
        "Maximizing nonprofit impact through smarter collaboration.",
        "SWAP is a community tool that helps nonprofits turn scarcity into abundance by sharing staff, volunteers, space, and best practices.",
        f'<div class="btns reveal d3"><a class="btn btn-green" href="{HUB}">Launch SWAP Hub</a>'
        f'<a class="btn btn-ghost" href="#intro">▶ Watch the intro <small>· 5 min</small></a></div>',
        short=False)

    body += f"""
<section class="section">
  <div class="wrap head-split">
    <div class="reveal"><p class="eyebrow">Why SWAP</p><h2>Every nonprofit has something to share. SWAP makes it easy.</h2></div>
    <div class="reveal d1"><p class="lede" style="max-width:none">Nonprofits often have resources that sit unused some of the time: a meeting room on Saturdays, a staff member with a free afternoon, equipment between projects. SWAP lets organizations offer those resources and request what they need from a trusted collaborative of peers, without the added strain of fundraising or competition.</p>
    <a class="textlink" href="/about/">Learn about SWAP →</a></div>
  </div>
</section>

<section class="section soft has-net">
  <canvas class="net" data-density=".7" aria-hidden="true"></canvas>
  <div class="wrap">
    <div class="center reveal" style="margin-bottom:3rem"><p class="eyebrow">How it works</p><h2>Five steps from need to impact.</h2></div>
    <div class="steps"><div class="steps-line" aria-hidden="true"></div>{steps_html}</div>
  </div>
</section>

<section class="section" id="intro">
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">Watch</p><h2>See how SWAP works.</h2>
      <p class="lede">A short introduction to the platform and the collaborative behind it: how nonprofits post what they have, request what they need, and build capacity together.</p>
      <div class="btns"><a class="btn btn-navy" href="{HUB}">Launch SWAP Hub</a></div>
    </div>
    <div class="reveal d2">{vimeo(806073258, "Introduction to SWAP")}</div>
  </div>
</section>

{voice_section("sarah-stanlick")}

<section class="section soft">
  <div class="wrap split">
    <div class="reveal">{img(m("2026/11/swap-codesign-table.jpg", 1400), "SWAP facilitator working with nonprofit staff at a workshop", zoom=True)}</div>
    <div class="reveal d1">
      <p class="eyebrow">Co-designed</p><h2>Built with nonprofits, not just for them.</h2>
      <p class="lede">SWAP is designed, tested, and refined alongside small-to-medium nonprofits serving historically marginalized and low-income communities. Researchers at Worcester Polytechnic Institute and Rensselaer Polytechnic Institute lead the co-design process, funded by the National Science Foundation.</p>
      <a class="textlink" href="/nonprofit-partners/">Meet our partners →</a>
    </div>
  </div>
</section>

<section class="section has-net">
  <canvas class="net" data-density=".6" aria-hidden="true"></canvas>
  <div class="wrap">
    <div class="reveal"><p class="eyebrow">In their words</p><h2>Hear it from our partners.</h2></div>
    <div class="quotes">
      <div class="quote-row reveal">
        {vimeo(835841090, "Kevin Armstrong, Maryland Works")}
        <blockquote>“Being able to work with the SWAP team to understand the value changed everything.”<footer><strong>Kevin Armstrong</strong> · Marketing &amp; Training Director, Maryland Works</footer></blockquote>
      </div>
      <div class="quote-row flip reveal">
        {vimeo(929790483, "Noah, ToolBank Baltimore")}
        <div>
          <blockquote>“This swap was valuable because it reduces our waste by 80%.”<footer><strong>Noah</strong> · ToolBank Baltimore</footer></blockquote>
          <div class="pair">
            {img(m("2026/11/toolbank-loading-dock.jpg", 800), "Two people loading a dolly at a warehouse loading dock", zoom=True)}
            {img(m("2026/11/toolbank-tool-truck.jpg", 800), "ToolBank Baltimore ambassador beside a truck full of shared tools", zoom=True)}
          </div>
        </div>
      </div>
      <div class="quote-row reveal">
        {vimeo(843336383, "Jen Spiker, Maryland Works")}
        <blockquote>“This is a platform that changes the way we think about collaboration.”<footer><strong>Jen Spiker</strong> · Senior Communications Specialist, Maryland Works</footer></blockquote>
      </div>
    </div>
  </div>
</section>

<section class="section soft">
  <div class="wrap">
    <div class="head-split">
      <div class="reveal"><p class="eyebrow">SWAP in action</p><h2>Real people. Real collaboration.</h2></div>
      <p class="lede reveal d1" style="max-width:none">From co-design workshops to pilot sessions, nonprofit staff across Howard County are shaping how SWAP works, one exchange at a time.</p>
    </div>
    <div class="gallery reveal">
      {img(m("2026/10/jenn-leading-a-workshop.png", 1600), "SWAP team leading a co-design workshop with nonprofit staff", zoom=True)}
      {img(m("2026/11/swap-andy-weixiao.jpg", 900), "Participant engaging in a SWAP activity", zoom=True)}
      {img(m("2026/11/swap-sticky-notes.jpg", 900), "Nonprofit member working through SWAP materials", zoom=True)}
      {img(m("2026/11/swap-team-laptop.jpg", 1600), "Nonprofit workers collaborating at a SWAP session", zoom=True)}
    </div>
  </div>
</section>

<section class="section dark has-net">
  <canvas class="net" data-tone="dark" data-density=".8" aria-hidden="true"></canvas>
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">Momentum</p><h2>Backed by research. Grounded in community.</h2>
      <div class="stats">
        <div class="stat"><div class="n"><span data-count="1.8" data-decimals="1" data-prefix="$" data-suffix="M">$1.8M</span></div><p>National Science Foundation award to the WPI and RPI research team</p></div>
        <div class="stat"><div class="n"><span data-count="9">9</span></div><p>Partner nonprofits piloting SWAP in Howard County, Maryland</p></div>
        <div class="stat"><div class="n" style="font-size:clamp(1.6rem,2.6vw,2.2rem);white-space:nowrap">501(c)(3)</div><p>Nonprofit entity established to scale SWAP for lasting impact</p></div>
      </div>
    </div>
    <div class="reveal d2">{loop("2026/11/swap-hero-loop.gif", "SWAP logo with its green arrows swapping places, above the tagline Sharing staff and resources between nonprofits", style="border-radius:var(--radius);overflow:hidden;background:#fff")}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="reveal head-row"><div><p class="eyebrow">News</p><h2>In the news.</h2></div><a class="btn btn-outline" href="/media-center/">Visit the Media Center →</a></div>
    <div class="news">
      <a class="card feature reveal" href="/media-center/#story-wpi-researchers-help-nonprofits" style="text-decoration:none">
        <img src="{m("2026/11/swap-roundtable.jpg", 1400)}" alt="" loading="lazy">
        <div class="body">
          <p class="meta">WPI News · New</p>
          <h3>WPI researchers help nonprofits share resources, save money, and strengthen community ties</h3>
          <p>WPI News reports on the SWAP research team and how nonprofits are using the platform to share resources.</p>
          <span class="textlink">Read it here →</span>
        </div>
      </a>
      <a class="card reveal d1" href="/media-center/#story-nsf-award" style="text-decoration:none;color:inherit">
        <div class="pic"><img src="{m("2026/11/swap-carlos-presenting.jpg", 900)}" alt="SWAP team member presenting at a workshop" loading="lazy"></div>
        <div class="body">
          <p class="meta">WPI News · NSF award</p>
          <h3>NSF awards WPI and RPI research team $1.8M to create a platform that helps nonprofits find resources and talent</h3>
          <p>The National Science Foundation grant funds the team building SWAP, a shared platform where nonprofits trade staff time, space and expertise instead of competing for them.</p>
          <span class="textlink">Read it here →</span>
        </div>
      </a>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="cta reveal">
      <canvas class="net" data-tone="dark" data-density=".6" aria-hidden="true"></canvas>
      <div>
        <p class="eyebrow" style="color:var(--green)">Get involved</p>
        <h2>Ready to share what you have and get what you need?</h2>
        <p>Join the next SWAP cohort, or support the Giving Fund to help more nonprofits build capacity together.</p>
        <div class="btns"><a class="btn btn-green" href="{JOIN}">Join the pilot</a><a class="btn btn-ghost" href="{GIVE}">Support the Giving Fund</a></div>
      </div>
      {img(m("2026/10/nonprofit-member-walking-into-swap.png", 1200), "Nonprofit staff arriving at a SWAP session")}
    </div>
  </div>
</section>

<section class="section soft">
  <div class="wrap support">
    <div class="reveal">{loop("2026/11/swap-codesign-sketch.gif", "Hand-drawn animation of lines and circles coming together into the word SWAP", style="border-radius:var(--radius);overflow:hidden;background:#fff")}</div>
    <div class="reveal d1">
      <p><strong>Co-Design</strong> process is led by researchers at Worcester Polytechnic Institute and Rensselaer Polytechnic Institute, and funded by a National Science Foundation (NSF) grant.</p>
      <p>Currently piloting and refining SWAP with community partners and nonprofits in Howard County.</p>
      <p>A 501(c)(3) nonprofit entity has been established to scale efforts and ensure a lasting impact.</p>
      <p class="eyebrow" style="margin-top:1.5rem">Financial support provided by</p>
      <ul>
        <li>Aber D. Unger Foundation</li><li>Barbara Shapiro</li><li>France-Merrick Foundation</li><li>T. Rowe Price Foundation</li><li>National Science Foundation Grants 2222713 and 2222697</li>
      </ul>
    </div>
  </div>
</section>
"""
    page("/", "Home", "SWAP is a community tool that helps nonprofits turn scarcity into abundance by sharing staff, volunteers, space, and best practices.", body,
         css=["voice.css"], js=["voice.js"])


# ------------------------------------------------------------------ ABOUT
def build_about():
    reading = [
        ("Resource sharing", "Sharing Sugar", "Brothers, J. (2021). Stanford Social Innovation Review.", "https://ssir.org/articles/entry/sharing_sugar"),
        ("Collective impact", "Centering Equity in Collective Impact", "Kania, J., et al. (2022). Stanford Social Innovation Review, 20(1), 38–45.", "https://ssir.org/articles/entry/centering_equity_in_collective_impact"),
        ("Nonprofit marketplaces", "How Food Banks Use Markets to Feed the Poor", "Prendergast, C. (2017). Journal of Economic Perspectives, 31(4), 145–62.", "https://pubs.aeaweb.org/doi/pdf/10.1257/jep.31.4.145"),
    ]
    cards = "".join(
        f'<a class="card reveal d{i + 1}" href="{u}" target="_blank" rel="noopener" style="text-decoration:none;color:inherit"><div class="body">'
        f'<p class="meta">{k}</p><h3>{t}</h3><p>{c}</p><span class="textlink">Read →</span></div></a>'
        for i, (k, t, c, u) in enumerate(reading))
    body = hero(m("2026/11/swap-sarah-yunus-presenting.jpg", 2200), "About SWAP",
                "Sharing makes every mission stronger.",
                "SWAP is a community tool that helps nonprofits obtain the resources and talents they need through sharing, not competition.")
    body += f"""
<section class="section">
  <div class="wrap head-split" style="margin-bottom:0">
    <div class="reveal"><p class="eyebrow">What SWAP is</p><h2>More capacity, without more fundraising.</h2></div>
    <p class="lede reveal d1" style="max-width:none">SWAP enables nonprofits to obtain the resources and talents they need to support their ongoing, mission-related work. Participating organizations grow their capacity without the added strain of fundraising and competition, and share their existing resources and talents with a collaborative of other nonprofits.</p>
  </div>
</section>

<section class="section soft">
  <div class="wrap split">
    <div class="reveal">{img(m("2026/10/yunus-partipating.png", 1200), "Participant engaging with a SWAP co-design activity", zoom=True)}</div>
    <div class="reveal d1">
      <p class="eyebrow">The SWAP Project</p><h2>Designed with the people who use it.</h2>
      <p>The SWAP Project team is iteratively designing, assessing, and refining the tool with small-to-medium nonprofits that provide critical social and human services, particularly for historically marginalized and low-income communities.</p>
      <p>Our goal is a community tool that honors the time and talents of nonprofit workers and lets organizations share in an inclusive, scalable, and fair way. The research team is also studying SWAP’s impact on workers, nonprofits, and the community, including inter-workplace mobility, meaningful work, and a sense of belonging and purpose.</p>
      <a class="textlink" href="/team/">Meet the team →</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">Where we are</p><h2>Piloting in Howard County, Maryland.</h2>
      <p>SWAP is being piloted with nonprofits in Howard County, with plans to expand through a collaborative co-design process. The Association of Community Services of Howard County is a special partner, and we thank them for their help with this collaboration.</p>
      <a class="textlink" href="/nonprofit-partners/">See our partners →</a>
    </div>
    <div class="reveal d1">{img(m("2026/10/nonprofit-workers333.png", 1200), "Nonprofit workers collaborating at a SWAP session", zoom=True)}</div>
  </div>
</section>

<section class="section dark has-net">
  <canvas class="net" data-tone="dark" data-density=".7" aria-hidden="true"></canvas>
  <div class="wrap" style="max-width:860px">
    <div class="reveal">
      <p class="eyebrow">Acknowledgments</p><h2>With gratitude.</h2>
      <p style="font-size:1.1rem">SWAP is deeply appreciative of Mike Mitchell for the initial idea and discussions. The SWAP Project is supported by the National Science Foundation under Grant Numbers 2222713 and 2222697. We also thank John Brothers and the T. Rowe Price Foundation for foundational support, as well as Barbara Shapiro, Paul Wolman, and the France-Merrick Foundation.</p>
      <p style="font-size:.9rem;color:#8ea2b8"><em>Any opinions, findings, conclusions, or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the National Science Foundation.</em></p>
    </div>
  </div>
</section>

<section class="section soft has-net">
  <canvas class="net" data-density=".6" aria-hidden="true"></canvas>
  <div class="wrap">
    <div class="reveal" style="margin-bottom:2rem"><p class="eyebrow">Further reading</p><h2>The ideas behind SWAP.</h2></div>
    <div class="cards3">{cards}</div>
  </div>
</section>
"""
    page("/about/", "About", "SWAP helps nonprofits obtain the resources and talents they need through sharing, not competition.", body,
         og_image=m("2026/11/swap-sarah-yunus-presenting.jpg", 1200))


# ------------------------------------------------------------------ RESOURCES
def build_resources():
    docs = [
        ("PDF", "Invitation to Join the SWAP Pilot", "An overview of the pilot and how your nonprofit can take part.", "2026/11/swap-invitation-to-join-pilot.pdf"),
        ("PDF", "Collaborative Agreement", "The agreement participating nonprofits sign to join the collaborative.", "2026/11/swap-collaborative-agreement.pdf"),
        ("GUIDE", "SWAP User Manual", "A step-by-step guide to every part of the SWAP Hub.", "2026/11/swap-hub-user-guide.pdf"),
        ("GUIDE", "Self-Guided Walk-through", "Explore the tool at your own pace before your first episode.", "2026/11/swap-self-guided-walkthrough.pdf"),
    ]
    docs_html = ""
    for i, (k, t, d, f) in enumerate(docs):
        url = m(f)
        docs_html += f"""<div class="doc reveal">
  <div class="row">
    <div class="icon">{k}</div>
    <div><h3>{t}</h3><p>{d}</p></div>
    <div class="actions">
      <button class="btn btn-outline" data-preview="v{i}" data-title="{esc(t)}" aria-expanded="false">Preview</button>
      <a class="btn btn-navy" href="{url}" target="_blank" rel="noopener">Open</a>
      <a class="btn btn-outline" href="{url}" download>Download</a>
    </div>
  </div>
  <div class="viewer" id="v{i}" data-src="{url}" hidden></div>
</div>"""

    db = "https://www.dropbox.com/sh/1ra9zs62po3kipi/AABRo5x5HUPqKzIAa4lS-Q4pa?dl=0&preview="
    tuts = [("Sign up for a SWAP cohort", "org-register.MP4"),
            ("Sign in and edit your nonprofit’s profile", "org-Future-Episode.mov"),
            ("Post your available resources and asking prices", "org-Offer-Round.MP4"),
            ("Bid on resources you want", "org-Valuation-Round.MP4"),
            ("View the results", "org-see-results.MP4"),
            ("Change your participation status for future episodes", "org-Future-Episode.mov")]
    tuts_html = "".join(
        f'<a class="tut reveal d{i % 3}" href="{esc(db + f)}" target="_blank" rel="noopener"><span class="play">'
        f'<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></span>'
        f'<span><small>Tutorial 0{i + 1}</small><h3>{t}</h3></span></a>'
        for i, (t, f) in enumerate(tuts))

    glossary = [
        ("Ask Value", "A value you give for an offer you are posting."),
        ("Bid on Needs", "Select this option from What I Need &gt; Ongoing to start bidding on posted resources, based on your needs."),
        ("Episode", "The entire process of completing a SWAP: confirming participation, posting your “haves,” bidding on other organizations’ resources, and receiving exchange results on a scheduled timeline."),
        ("Future Episodes", "Each future episode is a SWAP process that begins at its designated start time."),
        ("My Credit Balance", "The amount of credits you hold in your account at any given time."),
        ("My Current Bid", "The current bid value of the resource."),
        ("Participating", "Your participation status during an episode. Switch it by clicking the box under Participating before the deadline."),
        ("Place a Bid", "Give a value to a resource you are bidding on. Your bid should be no less than the Ask Value."),
        ("Post Haves", "Select this option from What I Need &gt; Ongoing to start offering your resources."),
        ("Total Ask Value", "The total credits of all your posted offers."),
        ("Total Bid Value", "The total credits of all your bids."),
        ("View Results", "Select this from Exchange Results &gt; Completed to see what you are giving and receiving."),
    ]
    gl_html = "".join(f'<div class="term" data-item><dt>{t}</dt><dd>{d}</dd></div>' for t, d in glossary)
    faq = [
        ("How do I join the SWAP pilot?", 'Contact Rita Hamlet, SWAP Project Coordinator, at <a href="mailto:rjeanhamlet@gmail.com">rjeanhamlet@gmail.com</a>. We’ll schedule a follow-up Zoom call to talk through expectations.'),
        ("What if my organization doesn’t have anything to offer right now?", "Think broadly about your resources. Are there days of the week when resources aren’t being used, or busy months when they definitely are? We have asset-mapping activities and guidance to help."),
        ("What should I include when I post a resource?", "Be as detailed as possible. For example, if you offer a copier for one hour, note the page limit, black-and-white or color, and whether paper is included."),
        ("How should I set the ask value?", "A high ask value lowers the chance your resource is bid on; a low one earns fewer credits if it’s won. Consider what the resource is worth to you and the credits you want it to earn."),
        ("Can I see what others are bidding?", "No. SWAP only shows your own bids, so your bid reflects the value to you rather than a comparison with others."),
        ("Will I be notified when I win a resource?", "Yes. The system emails you when bidding results are complete. You can also open the episode on the SWAP Hub, scroll to Exchange Results, and click View Results."),
        ("How can I view my exchange results?", "On the SWAP Hub, open the episode, scroll to the bidding results line, and select the blue “View Results” button. The “View the results” tutorial above walks through it."),
    ]
    faq_html = "".join(f'<details data-item><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)

    body = hero(m("2026/10/non-profit-member-.png", 2200), "Resources",
                "Everything you need to get started with SWAP.",
                "Documents, video tutorials, a glossary, and answers to common questions.",
                '<div class="btns reveal d3"><a class="btn btn-green" href="#documents">Documents</a><a class="btn btn-ghost" href="#tutorials">Tutorials</a><a class="btn btn-ghost" href="#reference">Glossary &amp; FAQ</a></div>')
    body += f"""
<section class="section" id="documents">
  <div class="wrap">
    <div class="reveal" style="margin-bottom:2rem"><p class="eyebrow">Documents</p><h2>Current SWAP documents.</h2></div>
    <div class="docs">{docs_html}</div>
  </div>
</section>

<section class="section soft">
  <div class="wrap split top">
    <div class="reveal">
      <p class="eyebrow">Getting started</p><h2>Your first SWAP, step by step.</h2>
      {img(m("2026/11/swap-rita-session.jpg", 1000), "Nonprofit staff working together at a SWAP session", zoom=True)}
    </div>
    <div class="reveal d1">
      <p class="lede" style="max-width:none">Working for, with, and as nonprofit staff is tough, but the mission makes it worth it. The SWAP Hub lets nonprofits like yours share resources with a coalition of peers. Like any tool, expertise comes from practice.</p>
      <h3>Designate an Organization Role</h3>
      <p>Each nonprofit registers one person who can offer and request resources on its behalf, often the Executive Director, a Volunteer Coordinator, or a lead programs person. They track upcoming SWAPs (called <em>episodes</em>) and coordinate internally about what to offer and request.</p>
      <h3>Map what you can offer</h3>
      <p>Most organizations have more to share than they think. Is your facility free on Saturdays? Is there an afternoon each week with no client appointments, when your receptionist’s time could be shared? Offering more earns more credits to get your requests met.</p>
    </div>
  </div>
</section>

<section class="section" id="tutorials">
  <div class="wrap">
    <div class="reveal" style="margin-bottom:2rem"><p class="eyebrow">Video tutorials</p><h2>Learn the SWAP Hub in six short videos.</h2></div>
    <div class="tutorials">{tuts_html}</div>
  </div>
</section>

<section class="section soft" id="reference">
  <div class="wrap">
    <div class="reveal" style="margin-bottom:1.5rem"><p class="eyebrow">Reference</p><h2>Glossary &amp; FAQ.</h2></div>
    <input class="search" id="ref-search" type="search" placeholder="Search terms and questions…" aria-label="Search glossary and FAQ">
    <div class="tabs" role="tablist">
      <button class="tab" role="tab" aria-selected="true" aria-controls="p-gl">Glossary · 12 terms</button>
      <button class="tab" role="tab" aria-selected="false" aria-controls="p-faq">FAQ · 7 answers</button>
    </div>
    <div id="p-gl" role="tabpanel" data-searchable><dl class="terms" style="margin:0">{gl_html}</dl><p class="empty" hidden>No matching terms.</p></div>
    <div id="p-faq" role="tabpanel" class="faq" data-searchable hidden>{faq_html}<p class="empty" hidden>No matching questions.</p></div>
  </div>
</section>
"""
    page("/resources/", "Resources", "SWAP documents, video tutorials, glossary and FAQ.", body)


# ------------------------------------------------------------------ TEAM
def group_for(org):
    o = org.lower()
    if "worcester" in o: return "wpi"
    if "rensselaer" in o: return "rpi"
    return "community"


def build_team():
    team = json.loads((ROOT / "data/team.json").read_text())
    cards, tpls = "", ""
    for i, p in enumerate(team):
        pid = f"t{i}"
        org = p["org"]
        cards += f"""<button class="person reveal d{i % 4}" data-modal="{pid}" data-group="{group_for(org)}">
  <div class="ph"><img src="{fix(p['img'], 600)}" alt="Photo of {esc(p['name'])}" loading="lazy"></div>
  <div class="info"><h3>{esc(p['name'])}</h3><p class="role">{esc(p['role'])}</p>{f'<p class="org">{esc(org)}</p>' if org else ''}</div>
</button>"""
        tpls += f"""<template id="{pid}"><div class="mhead"><img src="{fix(p['img'], 300)}" alt=""><div><h3>{esc(p['name'])}</h3><p>{esc(p['role'])}{(' · ' + esc(org)) if org else ''}</p></div></div><div class="mbody">{p['bio'] or '<p class="muted">Bio coming soon.</p>'}</div></template>"""

    body = hero(m("2026/11/swap-mike-presenting.jpg", 2200), "Our team", "The people behind SWAP.",
                "Researchers, practitioners, and coordinators working alongside nonprofits to design a collaborative way to share resources.")
    body += f"""
<section class="section">
  <div class="wrap">
    <div class="head-split" style="margin-bottom:2rem">
      <div class="reveal"><p class="eyebrow">Research team</p><h2>Meet the team.</h2></div>
      <p class="lede reveal d1" style="max-width:none">SWAP is led by faculty and students at Worcester Polytechnic Institute and Rensselaer Polytechnic Institute, with collaborators and community leaders who keep the work grounded in real nonprofit needs.</p>
    </div>
    <div class="filters" data-target="#people" role="tablist" aria-label="Filter team">
      <button class="tab" data-filter="all" aria-selected="true">Everyone</button>
      <button class="tab" data-filter="wpi" aria-selected="false">WPI</button>
      <button class="tab" data-filter="rpi" aria-selected="false">RPI</button>
      <button class="tab" data-filter="community" aria-selected="false">Collaborators &amp; community</button>
    </div>
    <div class="people" id="people">{cards}</div>
    <p class="muted" style="margin-top:1.5rem;font-size:.9rem">Select anyone to read their bio.</p>
  </div>
</section>
{tpls}
<section class="section soft has-net">
  <canvas class="net" data-density=".6" aria-hidden="true"></canvas>
  <div class="wrap split">
    <div class="duo reveal">
      {img(m("2026/11/swap-jen-resources.jpg", 900), "Jennifer Pazour leading a SWAP workshop with nonprofit staff", zoom=True)}
      {img(m("2026/11/swap-carlos-presenting.jpg", 900), "Facilitator helping nonprofit staff during a workshop", zoom=True)}
    </div>
    <div class="reveal d1">
      <p class="eyebrow">Co-design in action</p><h2>Research that happens in the room.</h2>
      <p class="lede">Through workshops and pilot cohorts, the team studies how nonprofit workers share time and talent, and how SWAP can foster meaningful work, belonging, and purpose.</p>
      <div class="btns"><a class="btn btn-navy" href="{JOIN}">Join the pilot</a></div>
    </div>
  </div>
</section>
"""
    page("/team/", "Team", "The researchers, practitioners and coordinators behind SWAP.", body,
         og_image=m("2026/11/swap-mike-presenting.jpg", 1200))


# ------------------------------------------------------------------ PARTNERS
def build_partners():
    parts = json.loads((ROOT / "data/partners.json").read_text())
    cards, tpls = "", ""
    for i, p in enumerate(parts):
        pid = f"p{i}"
        leaders = "".join(
            f'<div class="leader"><img src="{fix(x["img"], 120)}" alt=""><div><b>{esc(x["name"])}</b><span>{esc(x["title"])}</span></div></div>'
            for x in p["people"])
        site = f'<a class="btn btn-outline" href="{p["site"]}" target="_blank" rel="noopener">Website</a>' if p["site"] else ""
        cards += f"""<article class="partner reveal d{i % 3}">
  <div class="logo"><img src="{fix(p['logo'], 500)}" alt="{esc(p['logo_alt'])}" loading="lazy"></div>
  <div class="body">
    <h3>{esc(p['name'])}</h3>
    <p>{esc(p['tagline'])}</p>
    <div class="leaders">{leaders}</div>
    <div class="foot"><button class="btn btn-navy" data-modal="{pid}">About &amp; leadership</button>{site}</div>
  </div>
</article>"""
        people_html = ""
        for x in p["people"]:
            people_html += (f'<h4>{esc(x["name"])} · <span style="font-weight:500;color:var(--slate)">{esc(x["title"])}</span></h4>'
                            + (x["bio"] or ""))
        lead_head = ('<h4 class="eyebrow" style="margin-top:2rem">Leadership</h4>' if p["people"] else "")
        site_link = (f'<p style="margin-top:1.5rem"><a class="textlink" href="{p["site"]}" target="_blank" rel="noopener">Visit website →</a></p>'
                     if p["site"] else "")
        tpls += (f'<template id="{pid}"><div class="mhead"><img class="logo" src="{fix(p["logo"], 300)}" alt="">'
                 f'<div><h3>{esc(p["name"])}</h3><p>{esc(p["tagline"])}</p></div></div>'
                 f'<div class="mbody">{p["about"]}{lead_head}{people_html}{site_link}</div></template>')

    body = hero(m("2026/11/swap-andy-room.jpg", 2200), "Nonprofit partners", "The organizations shaping SWAP.",
                "A cohort of Howard County nonprofits is piloting SWAP and helping design a fairer, more collaborative way to share resources.")
    body += f"""
<section class="section">
  <div class="wrap">
    <div class="duo reveal">
      {img(m("2026/11/swap-partner-review.jpg", 1200), "Facilitator supporting nonprofit staff during a SWAP workshop", zoom=True)}
      {img(m("2026/11/swap-roundtable.jpg", 1200), "Nonprofit partners collaborating at a SWAP session", zoom=True)}
    </div>
    <p class="caption">Partner organizations at SWAP co-design sessions in Howard County.</p>
  </div>
</section>

<section class="section soft has-net">
  <canvas class="net" data-density=".5" aria-hidden="true"></canvas>
  <div class="wrap">
    <div class="reveal" style="margin-bottom:2rem"><p class="eyebrow">Pilot cohort</p><h2>Our partner nonprofits.</h2></div>
    <div class="partners">{cards}</div>
  </div>
</section>
{tpls}
<section class="section">
  <div class="wrap">
    <div class="cta reveal" style="grid-template-columns:1fr">
      <canvas class="net" data-tone="dark" data-density=".6" aria-hidden="true"></canvas>
      <div class="center">
        <p class="eyebrow" style="color:var(--green)">Join us</p>
        <h2>Want your nonprofit to be part of the next cohort?</h2>
        <p>Contact Rita Hamlet, SWAP Project Coordinator, to learn what participation looks like.</p>
        <div class="btns" style="justify-content:center"><a class="btn btn-green" href="{JOIN}">Email Rita</a><a class="btn btn-ghost" href="{HUB}">Launch SWAP Hub</a></div>
      </div>
    </div>
  </div>
</section>
"""
    page("/nonprofit-partners/", "Partners", "The Howard County nonprofits piloting and co-designing SWAP.", body,
         og_image=m("2026/11/swap-andy-room.jpg", 1200))


# ------------------------------------------------------------------ MEDIA CENTER
TYPE_LABEL = {"article": "News", "video": "Video", "motion": "Motion"}
PLAY_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'


def feed_media(it, big=False):
    """The visual part of a feed item."""
    if it.get("live") == "swapflow":
        return '<div class="fm live"><canvas class="swapflow" aria-label="Animation of resources moving between nonprofits"></canvas></div>'
    if it.get("loop"):
        mp4 = m(it["loop"]).rsplit(".", 1)[0] + ".mp4"
        return f'<div class="fm loop"><video src="{mp4}" autoplay muted loop playsinline aria-label="{esc(it["title"])}"></video></div>'
    pic = f'<img src="{m(it["image"])}" alt="" loading="lazy">'
    if it["type"] == "video":
        length = f'<span class="len">{esc(it["length"])}</span>' if it.get("length") else ""
        return f'<div class="fm vid">{pic}<span class="playbtn">{PLAY_SVG}</span>{length}</div>'
    return f'<div class="fm">{pic}</div>'


def feed_meta(it):
    bits = [esc(it["source"])] + ([esc(it["date"])] if it.get("date") else [])
    new = '<span class="newtag">New</span>' if it.get("new") else ""
    return f'<p class="meta"><span class="kind k-{it["type"]}">{TYPE_LABEL[it["type"]]}</span>{" · ".join(bits)}{new}</p>'


ACTION_LABEL = {"article": "Read →", "video": "Watch →", "motion": "View →"}


def feed_action(it):
    """Every item opens in the on-page story viewer (see site.js)."""
    return f'<button class="textlink stretch" data-story="{it["id"]}">{ACTION_LABEL[it["type"]]}</button>'


def feed_json(feed):
    """Feed data for the story viewer, with media paths resolved to site URLs."""
    out = []
    for it in feed:
        d = {k: it.get(k) for k in ("id", "type", "title", "source", "date", "summary", "url", "vimeo",
                                     "length", "live", "quote", "body", "new") if it.get(k)}
        if it.get("image"):
            d["img"] = m(it["image"])
        if it.get("loop"):
            d["mp4"] = m(it["loop"]).rsplit(".", 1)[0] + ".mp4"
        out.append(d)
    return json.dumps(out, ensure_ascii=False).replace("</", "<\\/")


def build_media_center():
    feed = json.loads((ROOT / "data/feed.json").read_text())
    featured = next((i for i in feed if i.get("featured")), feed[0])
    rest = [i for i in feed if i is not featured]

    feat = f"""<article class="feat reveal">
  {feed_media(featured, big=True)}
  <div class="fbody">
    {feed_meta(featured)}
    <h2>{esc(featured["title"])}</h2>
    <p>{esc(featured["summary"])}</p>
    {feed_action(featured)}
  </div>
</article>"""

    cards = "".join(
        f'<article class="fcard reveal d{i % 3}" data-group="{it["type"]}">{feed_media(it)}'
        f'<div class="fbody">{feed_meta(it)}<h3>{esc(it["title"])}</h3><p>{esc(it["summary"])}</p>{feed_action(it)}</div></article>'
        for i, it in enumerate(rest))

    counts = {t: sum(1 for i in feed if i["type"] == t) for t in TYPE_LABEL}
    body = f"""
<section class="mc-head has-net">
  <canvas class="net" data-tone="dark" data-density=".8" aria-hidden="true"></canvas>
  <div class="wrap">
    <p class="eyebrow reveal">Media Center</p>
    <h1 class="reveal d1">Stories, films and motion from SWAP.</h1>
    <p class="lede reveal d2">News coverage, partner stories and animations from the people building a fairer way for nonprofits to share.</p>
  </div>
</section>

<section class="section" style="padding-top:3rem">
  <div class="wrap">
    {feat}
    <div class="filters mc-filters" data-target="#feed" role="tablist" aria-label="Filter media">
      <button class="tab" data-filter="all" aria-selected="true">Everything · {len(rest)}</button>
      <button class="tab" data-filter="article" aria-selected="false">News · {counts["article"] - (featured["type"] == "article")}</button>
      <button class="tab" data-filter="video" aria-selected="false">Videos · {counts["video"] - (featured["type"] == "video")}</button>
      <button class="tab" data-filter="motion" aria-selected="false">Motion · {counts["motion"] - (featured["type"] == "motion")}</button>
    </div>
    <div class="feed" id="feed">{cards}</div>
  </div>
</section>

<dialog class="story" id="story" aria-label="Story viewer">
  <div class="st-bar">
    <div class="st-prog" aria-hidden="true"></div>
    <div class="st-tools"><span class="st-count"></span><button class="st-share" type="button">Copy link</button><button class="st-close" type="button" aria-label="Close">×</button></div>
  </div>
  <button class="st-nav st-prev" type="button" aria-label="Previous">‹</button>
  <div class="st-stage" aria-live="polite"></div>
  <button class="st-nav st-next" type="button" aria-label="Next">›</button>
  <p class="st-hint">Use ← → or swipe to move through stories</p>
</dialog>
<script type="application/json" id="feed-data">{feed_json(feed)}</script>
"""
    page("/media-center/", "Media Center", "News, partner stories, films and motion graphics from SWAP.", body,
         og_image=m(featured.get("image", "2026/11/swap-roundtable.jpg")), css=["story.css"], js=["story.js"])


# ------------------------------------------------------------------ INTERACTIVE
def build_interactive():
    body = f"""
<section class="section">
  <div class="wrap" style="max-width:980px">
    <div class="experience reveal">
      <canvas class="net" data-tone="dark" aria-hidden="true"></canvas>
      <p class="eyebrow">Interactive</p>
      <h2>What does sharing mean to you?</h2>
      <p class="lede">Meet <strong>Resa</strong>, a resource who spends time with the SWAP team. Join a guided conversation about what sharing means, discover how collaboration can help nonprofits access resources, and explore the film <em>(Ex)Change</em>.</p>
      <div class="btns" style="justify-content:center"><a class="btn btn-green" href="{INTERACTIVE}">Start the Interactive Experience</a></div>
      <p style="margin-top:1.5rem;font-size:.9rem;color:#8ea2b8">The interactive experience opens in a separate page. When you're finished, return here to explore more about SWAPShare.</p>
    </div>
  </div>
</section>
"""
    page("/interactive/", "Interactive", "Meet Resa and explore what sharing means to you.", body)


def build_404():
    body = """<section class="section"><div class="wrap center" style="max-width:640px">
<p class="eyebrow">404</p><h1>This page wandered off.</h1><p class="lede">It may have moved when the site was rebuilt.</p>
<div class="btns" style="justify-content:center"><a class="btn btn-navy" href="/">Go to the home page</a></div></div></section>"""
    page("/404-tmp/", "Page not found", "Page not found", body)
    src = OUT / "404-tmp/index.html"
    (OUT / "404.html").write_text(src.read_text())
    src.unlink(); src.parent.rmdir()


if __name__ == "__main__":
    build_home(); build_about(); build_resources(); build_team(); build_partners(); build_media_center(); build_interactive(); build_404()
    print("Built:", sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*.html")))
