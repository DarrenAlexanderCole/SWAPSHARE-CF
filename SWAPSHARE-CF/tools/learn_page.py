"""How it works page (/how-it-works/): three infographics from the SWAP Hub Self-Guided Walkthrough (2023).

Styles: public/assets/learn.css. Scroll-triggered motion: public/assets/learn.js.
"""

NAV = ("/how-it-works/", "How it works", "/about/")


def build(page, m, esc):
    body = """
<section class="lh-hero has-net">
  <canvas class="net" data-tone="dark" data-density=".6" aria-hidden="true"></canvas>
  <div class="wrap">
    <p class="eyebrow">How it works</p>
    <h1>Learn the SWAP Hub.</h1>
    <p class="lede">The basics from the SWAP Hub training walkthrough, in three pictures.</p>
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

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="cta">
      <canvas class="net" data-tone="dark" data-density=".6" aria-hidden="true"></canvas>
      <div>
        <p class="eyebrow" style="color:var(--green)">Try it</p>
        <h2>Ready to run a mock episode?</h2>
        <p>Set an ask, place sealed bids against a sample cohort, and watch resources and credits change hands.</p>
        <div class="btns"><a class="btn btn-green" href="/interactive/">Try the simulator</a><a class="btn btn-ghost" href="/resources/">SWAP Hub guides &amp; tutorials</a></div>
      </div>
    </div>
  </div>
</section>
"""
    page("/how-it-works/", "How it works",
         "How the SWAP Hub works, step by step: log in, list what you have, bid on what you need, and see who shared what.",
         body, og_image=m("2026/11/swap-roundtable.jpg"), css=["learn.css"], js=["learn.js"])
