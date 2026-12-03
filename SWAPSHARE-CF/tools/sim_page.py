"""SWAP Simulator page (/swap-simulator/): an animated explainer of a SWAP episode and a mock Offer + Bid round.

Styles: public/assets/sim.css. Behaviour + sample data: public/assets/sim.js (uses D3 from jsDelivr).
The steps and rules come from the SWAP Hub User Guide (April 2023). The cohort and numbers are made up for illustration.
"""

D3 = "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"


def build(page, m, esc):
    body = f"""
<section class="sim-hero">
  <div class="wrap">
    <div class="sim-hero-text">
      <p class="eyebrow">SWAP Simulator · prototype</p>
      <h1>Inside a SWAP episode.</h1>
      <p class="lede">Every episode moves through four steps. Nonprofits offer what they have, bid on what they need, and SWAP matches the two so the whole network comes out ahead.</p>
    </div>
    <div class="ex" aria-label="Animated diagram of a SWAP episode">
      <ol class="ex-steps">
        <li data-step="0"><b>01</b><span>Participation</span></li>
        <li data-step="1"><b>02</b><span>Offer round</span></li>
        <li data-step="2"><b>03</b><span>Bid round</span></li>
        <li data-step="3"><b>04</b><span>Exchange results</span></li>
      </ol>
      <div class="ex-track"><i></i></div>
      <svg class="ex-svg" viewBox="0 0 900 390" role="img" aria-label="Six nonprofits confirm, post offers to a shared market, bid on them, then exchange resources and credits"></svg>
      <p class="ex-cap" aria-live="polite">Nonprofits confirm they’re taking part in this cycle.</p>
    </div>
  </div>
</section>

<section class="section sim">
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

<script src="{D3}" defer></script>
"""
    page("/swap-simulator/", "SWAP Simulator",
         "See how a SWAP episode works: an animated explainer and a mock Offer and Bid round with sample nonprofits.",
         body, og_image=m("2026/11/swap-roundtable.jpg"), css=["sim.css"], js=["sim.js"])
