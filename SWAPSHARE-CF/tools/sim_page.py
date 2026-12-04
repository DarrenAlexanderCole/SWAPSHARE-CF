"""SWAP Simulator page (/swap-simulator/): infographics from the SWAP Hub training walkthrough, then a mock Offer + Bid round.

Styles: public/assets/sim.css. Behaviour + sample data: public/assets/sim.js (uses D3 from jsDelivr).
The steps and rules come from the SWAP Hub User Guide and Self-Guided Walkthrough (2023). The cohort and numbers are made up for illustration.
"""

D3 = "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"


def build(page, m, esc):
    body = f"""
<section class="sim-hero">
  <div class="wrap">
    <p class="eyebrow">SWAP Simulator · prototype</p>
    <h1>Learn the SWAP Hub.</h1>
    <p class="lede">The basics from the SWAP Hub training walkthrough in three pictures, then try a mock episode yourself.</p>
  </div>
</section>

<section class="section ig-sec">
  <div class="wrap">
    <div class="ig-head"><p class="eyebrow">01 · The walkthrough</p><h2>Your path through the SWAP Hub.</h2></div>
    <ol class="ig-path">
      <li><span class="ig-num">1</span><h3>Log in</h3><p>Go to swap-1.wpi.edu and click Sign In.</p><span class="ig-check">You can see the Ongoing Swap Episode page</span></li>
      <li><span class="ig-num">2</span><h3>List what you have</h3><p>Click <b>Offer Haves</b>, then Add New Offer for each resource.</p><span class="ig-check">At least three resources listed</span></li>
      <li><span class="ig-num">3</span><h3>Bid on what you need</h3><p>Click <b>Bid on Needs</b>, bid on offers and update a bid if you change your mind.</p><span class="ig-check">Bids placed on three offers</span></li>
      <li><span class="ig-num">4</span><h3>See exchange results</h3><p>Check <b>Resources I Am Giving</b> and <b>Receiving</b>; More Info shows who to contact.</p><span class="ig-check">Contact info found for each exchange</span></li>
      <li><span class="ig-num">5</span><h3>Join future episodes</h3><p>Tick the <b>Participating</b> box for upcoming episodes.</p><span class="ig-check">You know where to opt in</span></li>
    </ol>
  </div>
</section>

<section class="section ig-sec soft">
  <div class="wrap">
    <div class="ig-head"><p class="eyebrow">02 · Offer round</p><h2>Anatomy of an offer.</h2><p class="lede">Every resource you share is one offer. Here’s the training example: a color printer for a day.</p></div>
    <div class="ig-offer">
      <div class="ig-form" aria-label="Add New Offer form, filled in for an HP color printer">
        <div class="ig-form-top"><b>Add New Offer</b><span aria-hidden="true">×</span></div>
        <div class="ig-field" data-n="1"><label><i>*</i> Resource</label><div class="ig-input"><span>HP color printer</span></div></div>
        <div class="ig-field" data-n="2"><label><i>*</i> Ask Value</label><div class="ig-input"><span>10.00</span></div></div>
        <div class="ig-field" data-n="3"><label>Comments</label><div class="ig-input"><span>Maximum 150 black and white pages and 40 color pages; paper is not being provided.</span></div></div>
        <div class="ig-field" data-n="4"><label><i>*</i> Availability</label><div class="ig-input ig-two"><span>2023-03-27 09 am</span><span>2023-03-27 04 pm</span></div></div>
        <div class="ig-form-btns"><span class="ig-add">Add</span><span class="ig-cancel">Cancel</span></div>
      </div>
      <ol class="ig-notes">
        <li data-n="1"><b>Resource</b><span>Name the exact thing you’re sharing: staff time, space, equipment or expertise.</span></li>
        <li data-n="2"><b>Ask value</b><span>The credits you’re asking for. Bids must be higher. A high ask makes a bid less likely; a low one earns fewer credits.</span></li>
        <li data-n="3"><b>Comments</b><span>Limits and requirements, so the exchange goes smoothly: page counts, what’s included, what isn’t.</span></li>
        <li data-n="4"><b>Availability</b><span>When the resource can be used, from a start time to an end time.</span></li>
      </ol>
    </div>
    <div class="ig-actions">
      <p class="sim-label">Then, under Actions</p>
      <div class="ig-act"><span class="ig-chip">Edit</span><p>Fix details, e.g. raise the ask from 10 to 15 or end at 5 pm instead of 4 pm.</p></div>
      <div class="ig-act"><span class="ig-chip">Copy</span><p>List the same printer again on another day as <b>HP color printer 02</b>.</p></div>
      <div class="ig-act"><span class="ig-chip">Delete</span><p>Remove an offer you no longer want to share.</p></div>
    </div>
  </div>
</section>

<section class="section ig-sec">
  <div class="wrap">
    <div class="ig-head"><p class="eyebrow">03 · Listing formats</p><h2>Two ways to list a resource.</h2></div>
    <div class="ig-formats">
      <div class="ig-fmt">
        <h3>Time-specific</h3>
        <p class="muted">You know exactly when it’s available, so you can list it as several offers.</p>
        <div class="ig-cal">
          <div class="ig-day"><span>Mar 27</span><div class="ig-lane"><i class="ig-block" style="left:10%;width:70%"><b>HP color printer</b> 9 am – 4 pm</i></div></div>
          <div class="ig-day"><span>Mar 28</span><div class="ig-lane"><i class="ig-block d2" style="left:10%;width:80%"><b>HP color printer 02</b> 9 am – 5 pm</i></div></div>
          <div class="ig-hours"><span>8 am</span><span>1 pm</span><span>6 pm</span></div>
        </div>
        <p class="ig-benefit"><b>Benefit:</b> two offers can go to two nonprofits, so you can earn credits more than once.</p>
      </div>
      <div class="ig-fmt">
        <h3>Time-flexible</h3>
        <p class="muted">You know how long, not exactly when. Put the duration in Comments.</p>
        <div class="ig-cal">
          <div class="ig-day"><span>Mar 27–28</span><div class="ig-lane ig-window"><em style="left:5%;width:90%"></em><i class="ig-slide" style="width:20%"><b>Any 4 hrs</b></i><u style="left:50%"></u></div></div>
          <div class="ig-hours"><span>Mar 27, 9 am</span><span>Mar 28, 5 pm</span></div>
          <div class="ig-day"><span>May 1–19</span><div class="ig-lane ig-window"><em style="left:2%;width:96%"></em><i class="ig-slide slow" style="width:9%"><b>5 hrs</b></i></div></div>
          <div class="ig-hours"><span>Grant writer: starts after May 1</span><span>Done by May 19</span></div>
        </div>
        <p class="ig-benefit"><b>Benefit:</b> flexibility, especially for people’s time. One nonprofit gets it during the window.</p>
      </div>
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
         "Learn the SWAP Hub from the training walkthrough, then try a mock Offer and Bid round with sample nonprofits.",
         body, og_image=m("2026/11/swap-roundtable.jpg"), css=["sim.css"], js=["sim.js"])
