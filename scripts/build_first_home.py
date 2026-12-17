#!/usr/bin/env python3
"""Generates the static /first-home pages. Run: python3 scripts/build_first_home.py
Output is committed; there is no build step on Netlify."""
import html, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first-home")

# ---- Things we do not know. Shown on the page as highlighted placeholders. ----
BROKERAGE = "[BROKERAGE REGISTERED NAME: to confirm], Brokerage"
RUCHI_NAME = "[RUCHI'S REGISTERED NAME: to confirm]"
TITLE = "Broker"
PHONE, EMAIL = "416-910-3726", "ruchi@ruchibedi.com"
DRAFT = True  # True: noindex + visible draft banner. Set False after brokerage and tax sign-off.

CRA_TEMP = "https://www.canada.ca/en/revenue-agency/services/forms-publications/publications/notice346/ontario-enhanced-new-housing-rebate.html"
CRA_FTHB = "https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/gst-hst-rebates/first-time-home-buyers-gst-hst-rebate.html"
ON_PAGE = "https://www.ontario.ca/page/ontario-new-home-affordability-payment"
OFFICIAL = (f'<a href="{CRA_FTHB}" rel="noopener">CRA: first-time home buyers\' GST/HST rebate</a>, '
            f'<a href="{CRA_TEMP}" rel="noopener">CRA Notice 346: Ontario enhanced new housing rebate</a>, '
            f'<a href="{ON_PAGE}" rel="noopener">Ontario: New Home Affordability Payment</a>')

NAV = [("/first-home/", "Home"), ("/first-home/hst-relief/", "HST relief"), ("/first-home/projects/", "Projects"),
       ("/first-home/faq/", "FAQ"), ("/first-home/workshops/", "Workshops"), ("/first-home/book/", "Book a call")]

def ph(t): return f'<span class="ph">{html.escape(t)}</span>'

def page(path, title, desc, body, scripts=""):
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a>' for h, t in NAV)
    robots = '<meta name="robots" content="noindex,nofollow">' if DRAFT else ""
    banner = ('<div class="draft"><div class="wrap"><strong>Draft.</strong> Highlighted items are placeholders. '
              'Incentive wording is awaiting brokerage and tax review.</div></div>') if DRAFT else ""
    return f"""<!DOCTYPE html>
<html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | Your First Home GTA</title>
<meta name="description" content="{html.escape(desc)}">{robots}
<link rel="stylesheet" href="/first-home/assets/fh.css">
</head><body>
<a class="skip" href="#main">Skip to content</a>{banner}
<header class="site"><div class="wrap"><a class="brand" href="/first-home/">Your First Home GTA</a><nav class="main" aria-label="Main">{nav}</nav></div></header>
<main id="main" class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
<p><strong>{ph(BROKERAGE)}</strong></p>
<p>{ph(RUCHI_NAME)}, {TITLE}</p>
<p><a href="tel:{PHONE}">{PHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p><a href="/first-home/privacy/">Privacy</a> · <a href="/">talktoruchi.ca</a></p>
<p>General information only. It is not tax or legal advice. Rebate eligibility depends on your own situation and the builder's agreement; confirm with a tax professional and a lawyer.</p>
</div></footer>
<script src="/first-home/config.js"></script>
<script src="/first-home/assets/fh.js"></script>{scripts}
</body></html>
"""

def opts(items, first="Select"):
    return f'<option value="">{first}</option>' + "".join(f'<option>{html.escape(i)}</option>' for i in items)

def form(form_type, button, extra="", project=False, message=False):
    return f"""<form class="fh" data-fh-form data-form-type="{form_type}" data-consent-version="draft-1" novalidate>
<div class="row two"><label>Name<input type="text" name="name" autocomplete="name" required></label>
<label>Email<input type="email" name="email" autocomplete="email" required></label></div>
<div class="row two"><label>Phone (optional)<input type="tel" name="phone" autocomplete="tel"></label>
<label>City you are looking in<select name="city" required>{opts(["Toronto","Mississauga","Brampton","Vaughan","Markham","Richmond Hill","Oakville","Milton","Burlington","Ajax / Pickering / Whitby / Oshawa","Other GTA","Not sure yet"])}</select></label></div>
<div class="row two"><label>Budget<select name="budget" required>{opts(["Under $500,000","$500,000 to $750,000","$750,000 to $1,000,000","$1,000,000 to $1,500,000","Over $1,500,000","Not sure yet"])}</select></label>
<label>Property type<select name="property_type" required>{opts(["Condo","Townhome","Semi-detached","Detached","Not sure yet"])}</select></label></div>
<div class="row two"><label>When do you hope to buy?<select name="timeline" required>{opts(["0 to 3 months","3 to 6 months","6 to 12 months","More than 12 months","Just exploring"])}</select></label>
<label>Mortgage pre-approval<select name="preapproval_status" required>{opts(["Yes, I have one","In progress","Not yet","Not sure what this is"])}</select></label></div>
{'<input type="hidden" name="project" value="">' if project else ''}
{'<label>Anything you would like Ruchi to know (optional)<textarea name="message" rows="3" maxlength="1000"></textarea></label>' if message else ''}
<div class="hp" aria-hidden="true"><label>Leave blank<input type="text" name="company_website" tabindex="-1" autocomplete="off"></label></div>
<label class="consent"><input type="checkbox" name="email_consent"><span>Optional: I agree to receive emails from {ph("Ruchi's registered name")}, {TITLE}, {ph("brokerage name")}, Brokerage, about first-time home buying and new-home projects. I can unsubscribe at any time.</span></label>
<label class="consent"><input type="checkbox" name="sms_consent"><span>Optional: I agree to receive text messages at the number above. Message and data rates may apply. Reply STOP to opt out.</span></label>
<p class="note">Leaving these unticked does not stop Ruchi from replying to this request. See the <a href="/first-home/privacy/">privacy page</a>.</p>
<button class="btn" type="submit">{button}</button>
<div class="msg" role="status" aria-live="polite" hidden></div>
{extra}</form>"""

def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)

# -------- Messages (single source for both audiences) --------
FTB = ("Eligible first-time buyers may qualify for new-home GST/HST relief of up to $130,000 on homes up to $1,000,000. "
       "This does not end on March 31, 2027: the first-time rebates cover agreements through 2030.")
OTH = ("For other buyers, the temporary Ontario relief needs an agreement signed by March 31, 2027, construction started by "
       "December 31, 2028, and substantial completion by December 31, 2031.")

# -------- Landing --------
write("index.html", page("/first-home/", "Buying your first home in the GTA",
 "Plain-English help for first-time buyers in the GTA: new-home HST relief, projects, and a free consultation with Ruchi Bedi.",
f"""<h1>Buying your first home in the GTA, without the guesswork</h1>
<p class="lead">Straight answers on new-home HST relief, honest project information, and a pre-approval-first plan. No pressure.</p>
<p><a class="btn" href="/first-home/book/">Book a free consultation</a> <a class="btn alt" href="/first-home/hst-relief/">See how HST relief works</a></p>
<h2>Which message applies to you?</h2>
<div class="grid two">
<div class="card hl"><h3>If you are a first-time buyer</h3><p>{FTB}</p><p class="note">"Up to" and "eligible" matter: your amount depends on the price and your situation.</p></div>
<div class="card"><h3>If you are not buying for the first time</h3><p>{OTH}</p><p class="note">Check each project's dates against these deadlines.</p></div></div>
<p class="note">These are separate rebates. Do not add the amounts together; your tax professional can confirm what applies. Official sources: {OFFICIAL}.</p>
<h2>How Ruchi helps</h2>
<div class="grid three">
<div class="card"><h3>1. Get pre-approved</h3><p>Know your real budget before you look at a single project.</p></div>
<div class="card"><h3>2. Shortlist</h3><p>Projects that fit your budget, timeline and commute, with details checked and dated.</p></div>
<div class="card"><h3>3. Buy with a lawyer</h3><p>Understand the agreement, deposits and rebate treatment before you sign.</p></div></div>
<h2>Get the first-time buyer checklist</h2>
<p>Tell us a little about your plans and Ruchi will send a short checklist. {ph("Guide file not yet attached: to supply")}</p>
{form("guide", "Send me the checklist")}
"""))

# -------- HST relief --------
write("hst-relief/index.html", page("/first-home/hst-relief/", "New-home HST relief for GTA buyers",
 "Two different rules: first-time buyer rebates and the temporary Ontario relief. What each covers, deadlines, and official links.",
f"""<h1>New-home HST relief: two different rules</h1>
<p class="lead">Which one applies depends on whether you are an eligible first-time buyer. Read your own column, and do not add the two together.</p>
<div class="grid two">
<section class="card hl"><h2 style="margin-top:0">First-time buyers</h2>
<p>{FTB}</p>
<ul><li>Eligible buyers only; the buyer must meet the first-time and principal-residence tests.</li>
<li>The federal and Ontario first-time rebates have their own price limits and phase-outs above $1,000,000.</li>
<li>The Ontario New Home Affordability Payment is reduced by any federal first-time rebate you receive.</li></ul></section>
<section class="card"><h2 style="margin-top:0">Everyone else</h2>
<p>{OTH}</p>
<ul><li>Agreement date and both construction dates must be met.</li>
<li>A project that may finish after December 31, 2031 is a risk to check before you sign.</li>
<li>Amended, cancelled or assigned agreements can change eligibility.</li></ul></section></div>
<h2>Key dates at a glance</h2>
<div class="tablewrap"><table><thead><tr><th>Rule</th><th>Who</th><th>Dates</th></tr></thead><tbody>
<tr><td>First-time buyer rebates</td><td>Eligible first-time buyers</td><td>Agreements through 2030 (confirm exact dates on the CRA page)</td></tr>
<tr><td>Temporary Ontario relief</td><td>Other eligible buyers</td><td>Agreement by Mar 31, 2027 · construction start by Dec 31, 2028 · substantial completion by Dec 31, 2031</td></tr></tbody></table></div>
<h2>What to do next</h2>
<ol><li>Get a mortgage pre-approval early; lenders and lawyers need time before any deadline.</li>
<li>Ask the builder how the rebate is handled in the price and the agreement.</li>
<li>Have a lawyer and a tax professional confirm your situation before you sign.</li></ol>
<p><a class="btn" href="/first-home/book/">Talk it through with Ruchi</a></p>
<h2>Official sources</h2><p>{OFFICIAL}.</p>
<p class="note">Last reviewed against official pages: {ph("DATE: set at sign-off")}. Rules change; the official pages win over this page.</p>
"""))

# -------- FAQ --------
FAQ = [
("Does the March 31, 2027 deadline apply to me as a first-time buyer?",
 "Not in the same way. "+FTB.split(". ",1)[1]+" The March 31, 2027 date is the agreement deadline for the temporary Ontario relief that other buyers rely on. Confirm your own situation with a tax professional."),
("Can I add the first-time and temporary amounts together?","No. They are separate rules and amounts should not be added together. The Ontario payment is also reduced by any federal first-time rebate. A tax professional can tell you what applies to you."),
("What does \"up to\" mean?","The rebate depends on the purchase price, your eligibility and the date of your agreement. The amounts quoted are maximums for eligible buyers, not a promise."),
("What if the project will finish after December 31, 2031?","For the temporary relief, substantial completion by December 31, 2031 is a condition. Ask the builder for the expected completion date and what happens if it slips, and have your lawyer review it."),
("Do amended, cancelled or assigned agreements still qualify?","They can affect eligibility. For example, an older agreement that is amended, or one cancelled and re-signed, may not qualify, and assignments can depend on the dates of both agreements. Ask a tax professional before changing an agreement."),
("The builder offered an HST credit on the price. Is that safe?","A builder may credit the rebate on closing, but if the buyer turns out not to be entitled, the buyer can be responsible for repaying it. Make sure the agreement and your own eligibility are checked."),
("Why get pre-approved first?","It sets your real budget, speeds up decisions and avoids falling in love with something you cannot finance. Deposits are usually due in instalments, so plan for those too."),
("What does it cost to work with Ruchi?","{}".format("[TO CONFIRM with brokerage: wording on how the buyer's representative is paid and the representation agreement]")),
("Why are some projects missing from the Projects page?","Ruchi only lists a project when the builder has given permission to advertise it and the details were checked in the last 7 days. If a project is not shown, ask her directly."),
]
items = "".join(f'<details><summary>{html.escape(q)}</summary><p>{ph(a) if a.startswith("[TO CONFIRM") else html.escape(a)}</p></details>' for q, a in FAQ)
write("faq/index.html", page("/first-home/faq/", "First-time buyer FAQ",
 "Answers on new-home HST relief, deadlines, agreements and working with Ruchi.",
f"""<h1>First-time buyer FAQ</h1><p class="lead">Short answers, with the official sources below. Not tax or legal advice.</p>
{items}
<h2>Official sources</h2><p>{OFFICIAL}.</p>
<p><a class="btn" href="/first-home/book/">Ask Ruchi your question</a></p>
"""))

# -------- Book --------
write("book/index.html", page("/first-home/book/", "Book a free consultation",
 "Book a free first-time buyer consultation with Ruchi Bedi.",
f"""<h1>Book a free consultation</h1>
<p class="lead">A relaxed call to understand your budget, timeline and options. Ruchi replies within one business day.</p>
{form("consult", "Request my consultation", project=True, message=True)}
<p class="note">Prefer to talk now? <a href="tel:{PHONE}">{PHONE}</a>.</p>
"""))

# -------- Workshops --------
write("workshops/index.html", page("/first-home/workshops/", "First-time buyer workshops",
 "Online and in-person first-time buyer workshops in the GTA.",
f"""<h1>First-time buyer workshops</h1>
<p class="lead">Short, practical sessions. Bring your questions.</p>
<div class="card"><h3>Upcoming sessions</h3><p>{ph("Dates, topics and venue to be announced: no session is scheduled yet")}</p></div>
<h2>Get notified</h2><p>Leave your details and Ruchi will let you know when the next session is set.</p>
{form("workshop", "Notify me")}
"""))

# -------- Projects --------
write("projects/index.html", page("/first-home/projects/", "Projects for first-time buyers",
 "New-home projects Ruchi can show you, with details verified within the last 7 days.",
f"""<h1>Projects for first-time buyers</h1>
<p class="lead">Only projects with the builder's permission to advertise and details verified in the last 7 days appear here.</p>
<div id="fh-projects" class="grid two" aria-live="polite"><p class="note">Loading projects…</p></div>
<div id="fh-empty" class="card" hidden>
<h3>No projects are listed right now</h3>
<p>That does not mean there are none. Ask Ruchi for a shortlist that fits your budget; she will confirm current details with the builders.</p>
<p><a class="btn" href="/first-home/book/">Get a shortlist</a></p></div>
<noscript><p>Please enable JavaScript to see projects, or <a href="/first-home/book/">ask Ruchi for a shortlist</a>.</p></noscript>
<p class="note">Prices, deposits, occupancy and incentives change often and are set by builders. Confirm everything before you rely on it.</p>
"""))

# -------- Privacy (draft) --------
write("privacy/index.html", page("/first-home/privacy/", "Privacy",
 "How the Your First Home GTA forms use your information.",
f"""<h1>Privacy</h1>
<p class="msg" style="background:#fff4d6"><strong>Draft for brokerage and legal review.</strong> Not final.</p>
<p>When you use a form on these pages we collect: your name, email, optional phone number, city, budget, property type, timeline, pre-approval status, any message you write, whether you ticked each consent box, and the campaign link you arrived from (UTM parameters).</p>
<h2>How it is used</h2>
<ul><li>To reply to your request and arrange a consultation.</li>
<li>To send marketing emails or texts only if you ticked that box. You can withdraw consent at any time.</li>
<li>To understand which campaigns bring useful enquiries.</li></ul>
<h2>Who holds it</h2><p>Your details are stored in Ruchi's customer system, operated by {ph("Ruchi's registered name")}, {TITLE}, {ph("brokerage name")}, Brokerage. {ph("Retention period, service providers and access/withdrawal contact: to confirm with brokerage")}</p>
<h2>Contact</h2><p>Questions or requests to withdraw consent: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
"""))
print("built")
