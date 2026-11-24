# Bid Sources: How Each One Is Watched

Checked on 23 Nov 2026 against each site's public pages and robots.txt (the file where a site states which pages automated tools may read). The rule: **automate only where the site allows it.** Otherwise use the alerts the portal itself sends to registered vendors. CuCo is already registered with these agencies, and having a login does not mean automation is allowed.

| # | Source (owner's priority) | What we found | How CuCo Office gets the bids | Classification |
|---|---|---|---|---|
| 1 | **Miami-Dade County – INFORMS** (`supplier.miamidade.gov`) | Supplier portal behind a login (PeopleSoft). No public list or feed found | INFORMS **email notifications** to the registered supplier → read by the daily check | Feasible through **authorised email alerts** |
| 2 | **Broward County – BPRO** (`broward.bonfirehub.com`) | Public list of open opportunities (22 on 23 Nov), but robots.txt says `Disallow: /` for all bots | Bonfire **email notifications** for the vendor's categories → daily check | Direct reading **not recommended** (robots.txt). Feasible through **email alerts** |
| 3 | **Miami-Dade Public Schools – Procurement / DemandStar** | DemandStar sends bid alerts to registered vendors (free for the agencies you choose) | DemandStar **alert emails** → daily check | Feasible through **email alerts** (to verify once alerts start arriving) |
| 4 | **Palm Beach School District – BidNet Direct** (`bidnetdirect.com/private/...`) | The link is in BidNet's logged-in area; robots.txt blocks `/private/` | BidNet **alert emails** → daily check | Direct reading **not recommended**. Feasible through **email alerts** |
| 5 | **Urban League of Broward County** (`ulbroward.org/procurement`) | Public RFP list, no login; robots.txt allows it. 9 RFPs listed, all marked CLOSED on 23 Nov | **Read automatically every morning** (one request per day) | **Fully feasible** (tested against the live page) |
| – | Broward County Public Schools (`bcps.browardschools.com/research/slp/`) | Page could not be opened during the check | Add by hand for now | **Requires further investigation** |

## Email alerts: what has to be true

The daily check reads the Gmail of **the Google account that runs CuCo Office**. It looks for emails from `bonfirehub.com`, `bidnetdirect.com`, `demandstar.com`, `miamidade.gov`, `dadeschools.net`, `palmbeachschools.org`, `browardschools.com` and `sam.gov`, or any email labelled **`cuco-bids`**, from the last 14 days. Each email becomes one bid. It's then labelled `cuco-bids-done`, so it's never read twice.

Two things are needed. Each is a one-time step, and only the second may need the owner:

1. **Alerts must be switched on** in each portal for CuCo's categories (marketing, advertising, communications, graphic design, web). Most registered vendors already get them. Check whether bid emails already arrive.
2. **The alerts must reach that Gmail.** Either run CuCo Office from the account that already receives them, or add one auto-forward rule in the inbox that gets them (Gmail: *Settings → Filters → From: bonfirehub.com OR bidnetdirect.com OR demandstar.com … → Forward to …*).

## How matching works

Each bid is scored on its title and summary:

| Signal | Points |
|---|---|
| Marketing, advertising, branding, social media, media buying | +3 each |
| Communications, PR, outreach, web/digital, creative/design, video, campaigns, SEO | +2 each |
| Content, bilingual/Spanish | +1 each |
| Certification words (SBE, small business, set-aside, MBE, WBE, HABE, LDB) | +2 (only if already relevant) |
| Clearly outside CuCo's work in the title (construction, HVAC, janitorial, vehicles, laptops…) | −4 |

**Strong match** = 5 or more · **Possible match** = 3–4 · otherwise hidden under *Not for us*.

Tested on the 9 real Urban League listings: "Marketing and Outreach Services" scored **strong**, "Marketing Services RFQ" **possible**, and laptops, vans, flooring and cubicles **not a match**.

To tune it, edit `matchBid()` in **both** `Code.gs` and `Index.html`; they must stay identical.

## Not used, on purpose

- **No logging into portals with CuCo's password, and no scraping of login areas.** That breaks the portals' terms, and holding credentials doesn't grant permission.
- **No reading Bonfire's public data feed.** It works technically, but robots.txt forbids it.

## Possible additions

| Source | Route | Classification |
|---|---|---|
| SAM.gov (federal) | Official free API with an API key, or SAM.gov saved-search emails (already recognised) | Feasible through official API |
| Florida Vendor Bid System | Vendor notifications by email | Requires further investigation |
| Paid aggregators (GovSpend, BidNet paid tier) | Their alert emails | Feasible, but costs money (owner said no) |
