# CuCo Office: Project Brief

**Version:** 3.1 · **Date:** 23 Nov 2026 · **Audience:** intern and internship supervisor
**Replaces:** v1 (automation proposal) and v2 (Excel workbook, kept in `archive/`)

---

## 1. The Situation

| What the owner wants | Her limits |
|---|---|
| Make more money (priority 1) | No money for tools |
| Time back from admin (priority 2) | No time for meetings or questions |
| Find government bids that fit CuCo (her request, 23 Nov) | Not comfortable with spreadsheets |
| A CRM built from her 9,000+ LinkedIn connections (her request, 23 Nov) | |

**Confirmed (23 Nov, from the owner):**
- Priority sources: Miami-Dade County (INFORMS), Broward County (BPRO), Miami-Dade Public Schools (DemandStar), Palm Beach School District (BidNet Direct), Urban League of Broward County.
- Website `thecucompany.com`, LinkedIn (personal and company page), Instagram "Cucompany".

**Design rule:** it must make sense in 10 seconds on a phone. The intern does all the setup. The owner does one 2-minute task: request her LinkedIn file, which only she can do.

## 2. The Solution: CuCo Office

A free private web app (Google Apps Script plus a Google Sheet) with six tabs and one **Add** button.

| Tab | What it does | Owner's priority |
|---|---|---|
| **Today** | New matching bids · who to follow up with · tasks due · late payments · money in, owed and in the pipeline | Time + money |
| **Bids** *(new)* | Government opportunities from her 5 sources, scored for fit (Strong / Possible), with deadlines. One tap: **We'll bid** (moves it to Sales with a reminder a week before the deadline), **Save**, or **Not for us** | Money |
| **Sales** | Pipeline: New → Talking → Proposal sent → Won / Lost, follow-up reminders | Money |
| **People** *(new)* | **Clients**, plus her **LinkedIn network**: imported from LinkedIn's official export, searchable, filtered to *Best to contact* (decision makers, government and school contacts, marketing people). Each person gets a ready-written message (English or Spanish) to copy, plus **Add to Sales** and **I contacted them** | Money |
| **To-do** | Tasks by Late / Today / This week | Time |
| **Money** | Paid, owed and late invoices | Money |

Plus: a **daily 7am bid check** and an optional **morning email** to her listing new matching bids. If she never opens the app, she still sees the bids.

## 3. How Bids Are Found (details in `app/BID_SOURCES.md`)

| Source | Method | Status |
|---|---|---|
| Urban League of Broward | Public page read daily (allowed by robots.txt) | **Tested on the live page:** 9 listings parsed correctly |
| Miami-Dade INFORMS, Broward BPRO, M-DCPS / DemandStar, Palm Beach / BidNet | The portals' own bid-alert emails, read from the app's Gmail | Built. **Needs alert emails to reach that inbox**, then tested on real emails |
| Broward Schools page | Couldn't be opened | Add by hand for now |

No logging in with her passwords, no scraping where robots.txt or terms forbid it. That's why Bonfire's public data feed isn't used.

## 4. LinkedIn: Rules We Follow

- **Allowed:** LinkedIn's own "Get a copy of your data → Connections" export, imported into her private Sheet.
- **Not used:** scraping tools, browser extensions or automatic messaging. They break LinkedIn's terms and can get her account restricted. The app writes the message; she sends it herself.
- **Limit:** LinkedIn includes an email address only for connections who chose to share it. Everyone else is contacted through their LinkedIn profile.

## 5. How It Works

```mermaid
flowchart LR
  Owner(("Owner<br/>phone / laptop")) -->|link + access code| App["CuCo Office<br/>(Apps Script web app)"]
  App <--> Sheet[("Google Sheet<br/>Clients · Leads · To-dos · Invoices · Notes · Bids · LinkedIn network")]
  ULBC["Urban League RFP page"] -->|daily 7am read| App
  Mail["Bid-alert emails<br/>INFORMS · Bonfire · DemandStar · BidNet"] -->|daily 7am, Gmail| App
  LI["LinkedIn Connections.csv<br/>(official export)"] -->|import in app| Sheet
  Web["Website form / Zapier / n8n"] -->|webhook| App
  App -->|morning digest| Email(("Owner's email"))
```

**Cost:** $0 (Google Sheet, Apps Script, Gmail).

## 6. Status

| Item | Status |
|---|---|
| App screens: Today, Bids, Sales, People (clients + LinkedIn network), To-do, Money | **Tested in the browser** (phone, desktop, light and dark). Checked: bid → Sales with reminder; LinkedIn CSV import (LinkedIn's preamble lines, quoted commas, duplicates skipped); contact → Sales; follow-up, to-do and paid actions |
| Bid matching | **Tested** on 9 real Urban League titles plus examples |
| Urban League reader | **Tested** against the live page's HTML (run locally, not yet on Google) |
| Gmail alert reader, daily trigger, digest email, webhook | **Written, not yet run on Google**. First run during setup |
| Clickable demo with example data | Published; private until shared from its Share menu |
| Owner's LinkedIn file | **Waiting on her** (Message 1) |

## 7. Files

| File | For |
|---|---|
| `app/Index.html`, `app/Code.gs`, `app/appsscript.json` | The app |
| `app/SETUP.md` | Intern: install (~45 min) |
| `app/BID_SOURCES.md` | Source-by-source feasibility and matching rules |
| `app/INTEGRATIONS.md` | Website form, Zapier/n8n, reports, export |
| `deliverables/02-owner-guide.md` | Owner: one-screen guide (Spanish/English) |
| `deliverables/03-message-to-owner.md` | The two messages to send her (Spanish) |
| `demo/`, `tools/build_demo.py` | Shareable demo |
