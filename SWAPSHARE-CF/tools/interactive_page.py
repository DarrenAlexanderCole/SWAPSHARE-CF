"""Interactive page (/interactive/): a mock SWAP episode you can play (D3) and the Resa experience, both on the page.

Styles: public/assets/sim.css. Behaviour + sample data: public/assets/sim.js (D3 from jsDelivr).
The rules come from the SWAP Hub User Guide (2023). The cohort and numbers are made up for illustration.
Resa lives in its own repo (swapshare-interactive) and is embedded here.
"""

D3 = "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"
RESA = "https://darrenalexandercole.github.io/swapshare-interactive/"


def build(page, m, esc):
    body = f"""
<section class="sim-hero has-net">
  <canvas class="net" data-tone="dark" data-density=".6" aria-hidden="true"></canvas>
  <div class="wrap">
    <p class="eyebrow">Interactive</p>
    <h1>Try SWAP for yourself.</h1>
    <p class="lede">Run a mock episode as a nonprofit in a sample cohort, then meet Resa and explore what sharing means to you.</p>
    <div class="btns"><a class="btn btn-green" href="#simulator">Run a mock episode</a><a class="btn btn-ghost" href="#resa">Meet Resa</a><a class="btn btn-ghost" href="/how-it-works/">How it works</a></div>
  </div>
</section>

<section class="section sim" id="simulator">
  <div class="wrap">
    <div class="head-split" style="margin-bottom:2rem">
      <div><p class="eyebrow">Try it</p><h2>Run a mock episode.</h2></div>
      <p class="lede" style="max-width:none">You’re <strong>Your Nonprofit</strong> in a small sample cohort. Set an ask value for what you’re offering, place sealed bids on what you need, then run the exchange. The other organizations and their bids are made up.</p>
    </div>

    <div class="sim-grid">
      <aside class="sim-you">
        <p class="sim-label">Your nonprofit</p>
        <div class="sim-bal"><span>Credit balance</span><b id="sim-balance">80</b></div>
        <div class="sim-offer">
          <p class="sim-label">02 · Offer round · What we have</p>
          <h3>Event tables &amp; chairs</h3>
          <p class="muted">10 tables and 60 chairs, one weekend. You load, they pick up.</p>
          <label class="sim-ask"><span>Ask value <output id="sim-ask-out">10</output> credits</span>
            <input id="sim-ask" type="range" min="4" max="30" step="1" value="10"></label>
          <p class="sim-hint">A high ask makes a bid less likely; a low one earns fewer credits.</p>
        </div>
        <div class="sim-meter">
          <div class="sim-meter-top"><span>Total bid value</span><b><span id="sim-total">0</span> / <span id="sim-cap">80</span></b></div>
          <div class="sim-meter-bar"><i id="sim-meter-fill"></i></div>
          <p class="sim-hint" id="sim-meter-note">You can only be awarded what you can afford: your balance plus credits you earn this episode.</p>
        </div>
      </aside>

      <div class="sim-market">
        <div class="sim-market-head">
          <p class="sim-label">03 · Bid round · What we need</p>
          <p class="sim-hint">Bids are sealed: you only see your own. A bid must be higher than the ask value.</p>
        </div>
        <div class="sim-rows" id="sim-rows"></div>
        <div class="sim-actions">
          <button class="btn btn-green" id="sim-run" type="button">Close bidding &amp; run the exchange</button>
          <button class="btn btn-outline" id="sim-reset" type="button">Clear my bids</button>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section sim-results" id="sim-results" hidden>
  <div class="wrap">
    <div class="head-split" style="margin-bottom:1.5rem">
      <div><p class="eyebrow">04 · Exchange results</p><h2>Who shared what.</h2></div>
      <p class="lede" style="max-width:none" id="sim-summary"></p>
    </div>
    <div class="sim-net-wrap">
      <svg class="sim-net" viewBox="0 0 760 520" role="img" aria-label="Network of the sample nonprofits showing each exchange"></svg>
      <div class="sim-legend"><span class="lg-res">Resource</span><span class="lg-cred">Credits</span><button class="btn btn-outline sim-replay" type="button" id="sim-replay">Replay</button></div>
    </div>
    <div class="sim-cols">
      <div class="sim-card"><h3>Resources I am receiving</h3><div id="sim-recv"></div></div>
      <div class="sim-card"><h3>Resources I am giving</h3><div id="sim-give"></div></div>
    </div>
    <div class="sim-card sim-bars-card">
      <h3>Credit balances, before and after</h3>
      <div class="sim-bars-wrap"><svg class="sim-bars" viewBox="0 0 760 300" role="img" aria-label="Bar chart of each nonprofit's credits before and after the exchange"></svg></div>
    </div>
    <div class="sim-card sim-why" id="sim-why"></div>
    <div class="btns"><a class="btn btn-navy" href="#sim-rows" id="sim-again">Try different bids</a><a class="btn btn-outline" href="/resources/">Read the SWAP Hub guide</a></div>
    <p class="sim-foot">Simplified for illustration. Higher bids are more likely to win; each award is paid at the bid placed; no one is awarded more than their balance plus incoming credits. The real SWAP Hub matches offers to maximize benefit across the whole network.</p>
  </div>
</section>

<section class="section resa-sec" id="resa">
  <div class="wrap">
    <div class="head-split" style="margin-bottom:1.75rem">
      <div><p class="eyebrow">Interactive experience</p><h2>What does sharing mean to you?</h2></div>
      <p class="lede" style="max-width:none">Meet <strong>Resa</strong>, a resource who spends time with the SWAP team. Join a guided conversation about what sharing means, discover how collaboration helps nonprofits access resources, and explore the film <em>(Ex)Change</em>.</p>
    </div>
    <div class="resa-frame">
      <iframe src="{RESA}" title="Meet Resa: the SWAP interactive experience" loading="lazy" allow="autoplay; fullscreen; microphone; camera; clipboard-write" allowfullscreen></iframe>
    </div>
    <div class="resa-bar">
      <button class="btn btn-navy" type="button" id="resa-full">Full screen</button>
      <a class="textlink" href="{RESA}" target="_blank" rel="noopener">Open in a new tab ↗</a>
    </div>
  </div>
</section>

<script src="{D3}" defer></script>
"""
    page("/interactive/", "Interactive",
         "Run a mock SWAP episode and meet Resa: interactive ways to explore how nonprofits share resources.",
         body, og_image=m("2026/11/swap-roundtable.jpg"), css=["sim.css"], js=["sim.js"])
