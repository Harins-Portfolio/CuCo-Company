# CuCo Office: a zero-cost revenue operations system for a small agency

**A RevOps project for a Miami marketing and branding agency.** I replaced a hand-maintained monthly profitability spreadsheet, scattered client records and manual bid-hunting with one system that covers the whole revenue cycle: **opportunity → pipeline → won deal → recurring revenue → margin → forecast**. Everything runs on Google Workspace, so it costs **$0 a month**.

**Role:** RevOps lead and builder: discovery, process design, data model, migration and implementation, end to end.

> **Try it:** run the app locally in demo mode (see [Run the demo](#run-the-demo)). The demo uses example data only. No client data is in this repository.

---

## The business problem

The agency runs on retainers (social media, websites, digital marketing) plus one-off creative work. Before this project, the revenue data lived in three disconnected places:

| Area | How it worked | RevOps cost |
|---|---|---|
| **Profitability** | A spreadsheet copied every month: one tab per month, totals linked by cell address (`'June'!L63`), margin sometimes typed in by hand | Totals broke silently (`#REF!`, `#NULL!`, cells counted twice). No year-over-year view and no forecast. |
| **Clients** | One client spelt several ways across months (e.g. *Acme Hotel* / *Hotel Acme* / *Acme Hotle*) | No reliable revenue per account, no lifetime value, no client ranking |
| **Pipeline** | Quotes kept as loose rows at the bottom of each month's sheet; government bids found by checking portals by hand | No pipeline value, no expected margin on deals, missed bid deadlines |
| **Invoicing** | QuickBooks (works well) | Kept as it is. The system doesn't duplicate it. |

**The goal:** the owner types only the facts (a new client, a fee, a team cost, a change this month). The system does every calculation, and the numbers can't drift.

---

## What I built

### 1. One revenue model in place of 46 monthly tabs
Each project is entered **once**: client, service line, monthly fee, direct team cost, start month and (optional) end month. Revenue for any month is calculated:

```
revenue(project, month) = override(project, month) ?? project.usual_fee   if start ≤ month ≤ end
```

- **Exceptions only.** If one month was different (extra scope, a discount), she changes that month. The other months keep the usual numbers.
- **Built-in forecast.** Ongoing retainers carry forward automatically, so next year shows contracted recurring revenue from day one.
- **Totals can't break.** No total is ever stored; every figure is recomputed from the project rows.

### 2. Revenue & margin dashboard
- **KPIs:** Billed, Team cost, Gross profit, Margin %, each with **▲/▼ vs last year**.
- **Month-by-month chart:** billed vs team cost, with forecast months shaded.
- **Revenue mix by service line**, with margin per line.
- **Client ranking** by profit; tapping a client opens that client's own dashboard (annual and lifetime value).
- **"Worth a look":** a list of projects keeping less than 20% after paying the team.
- **Overhead kept apart.** The agency's own costs (rent, tools, hosting) are kept out of client margin and shown as *Profit after own costs*. Mixing them in made the agency's own overhead look like unprofitable clients.

### 3. Account management (Clients tab)
- Clients are treated as **accounts**: each shows what's running now, revenue this year and margin.
- **Account status comes from projects** (*working now / no work now*), not from a field someone forgets to update.
- Contacts (the owner's LinkedIn network) live separately under **People**, so accounts and people aren't mixed.

### 4. Pipeline: from opportunity to revenue
- **Government bids:**
  - a daily job collects bids from permitted sources: public pages that allow it, plus bid-alert emails;
  - each bid is scored against the agency's services and NAICS-style keywords;
  - the owner gets a morning email digest;
  - **We'll bid** moves a bid into Sales with a follow-up reminder set before the deadline.
- **Sales pipeline:** *New → Talking → Proposal sent → Won / Lost*, with follow-up dates.
  - Each quote carries **price, expected team cost and monthly vs one-off**.
  - So the pipeline shows **expected margin**, not only top-line value.
- **Won → project in one tap.** The project form opens pre-filled (fee, cost, service, start month), so a closed deal goes straight into the revenue and forecast figures.

### 5. Monthly close in about 2 minutes
At the start of each month, the home screen asks her to **check this month's numbers**. Every running project is listed with its usual amounts. She taps:
- **Change** for anything different;
- **Finished** for anything that ended;
- **All correct** when she's done.

The month is marked as checked, so confirmed months and forecast months are easy to tell apart. This replaced copying last month's sheet.

### 6. Historical migration and data cleaning
A Python converter (`tools/excel_to_profit_csv.py`) migrates **three years of monthly sheets** into the new model:

- **Handles changing layouts.** Column positions moved over the years, so it finds them from each sheet's header row.
- **Merges client name variants.** About 260 spellings became about 170 accounts, using exact aliases plus keyword rules (e.g. *Catalogue ACME*, *Stickers ACME* → account *ACME*, projects *Catalogue*, *Stickers*).
- **Writes a review list** of every grouping and every row with an amount but no name, so the owner confirms the assumptions instead of trusting them blindly.
- **Checks totals against the source.** It prints per-month totals and compares them with the owner's own TOTAL rows. Every difference was traced to a formula in the original sheet (e.g. a cell added twice), not to the migration.
- **Safe to re-run.** Clients match on a normalised name and projects on client + name + service line, so importing again updates instead of duplicating.

---

## Automations

Everything below runs without anyone opening a spreadsheet. The owner only steps in when a decision is needed.

| # | Automation | Trigger | What happens | Manual work it replaces |
|---|---|---|---|---|
| 1 | **Daily bid sweep** | Time trigger, every morning at about 7:00 | Reads the permitted public bid pages and bid-alert emails (Gmail search + label); dedupes against bids already seen; marks processed emails | Opening each portal and inbox to look for new tenders |
| 2 | **Bid scoring** | Each new bid | Scores the bid against the agency's services and keywords (*Strong / Possible / Not a fit*) and flags the deadline (*3 days left*, *Closes today*) | Reading every notice to decide if it's relevant |
| 3 | **Morning digest email** | After the sweep, only when there's something new | Sends the owner a short email listing the new matching bids; no email on quiet days | Remembering to check |
| 4 | **Bid → pipeline handoff** | Owner taps *We'll bid* | Creates a Sales opportunity with a follow-up date one week before the deadline (or tomorrow if it's close) | Copying the bid into a tracker and setting a reminder |
| 5 | **Inbound lead capture** | Website form, Zapier, Make or n8n posts to the webhook | Creates a *New* opportunity with today's follow-up date. Token check plus a hidden spam-trap field | Retyping website enquiries from email |
| 6 | **Follow-up queue** | Every time the app opens | Lists who is due or overdue for a follow-up on the home screen, with counts on the menu | A memory or sticky-note system |
| 7 | **Won → revenue** | Opportunity marked *Won* | Opens the client project pre-filled with fee, team cost, service line, start month (and end month for one-off work) | Re-entering the deal in the profitability sheet |
| 8 | **Revenue roll-forward** | Every calculation | Ongoing retainers carry forward month by month; the following year is forecast automatically | Copying last month's tab and re-linking totals |
| 9 | **Account status** | Every calculation | A client is *Working now* or *No work now* according to its running projects | Updating a status field by hand (and forgetting to) |
| 10 | **Monthly close prompt** | First visit of each month | Asks the owner to confirm the month's numbers. Only the exceptions are typed, then the month is marked checked | Building a new month sheet |
| 11 | **Margin alerts** | Every calculation | *Worth a look* lists projects keeping less than 20% after paying the team | Spotting thin margins by eye across tabs |
| 12 | **Network prioritisation** | LinkedIn export imported | Tags thousands of connections (decision makers, government and schools, marketing) and drafts an outreach message in Spanish or English for the owner to send herself | Scrolling the network to decide who to contact |

**Guardrails:**
- Every automation works through official exports, public pages that allow it, or email the owner already receives.
- Nothing logs into portals, scrapes LinkedIn or sends messages on the owner's behalf.

---

## Optimisation

Beyond automating steps, the redesign changed *how much* work each process needs:

- **Enter once, change by exception.** A retainer is typed once; after that, only the months that differ are touched. Monthly data entry dropped from every project to only what changed.
- **Calculate, never store totals.** Every monthly, client, service-line and annual figure is derived on the fly. Whole classes of errors are gone: broken links, double-counted cells, totals typed by hand.
- **One record per client.** About 260 spellings were consolidated into about 170 accounts, so revenue, margin and lifetime value add up per real client.
- **Overhead out of client margin.** Rent, tools and the agency's own hosting were being read as unprofitable "clients". Separating them made the client ranking and the *Worth a look* list accurate.
- **Expected margin at quote time.** Quotes carry a team cost, so deals are compared on profit, not price, before they're won.
- **Fewer tools, not more.** Invoicing stays in QuickBooks: a duplicate invoices module was built, reviewed with the owner, and removed. The whole system runs on the Google account the agency already has, at **$0 a month**.
- **Phone-first.** Everything the owner does day to day takes a few taps on a phone, between client meetings.

---

## Architecture

```mermaid
flowchart LR
    subgraph Sources
        B1[Public bid pages<br/>robots.txt respected]
        B2[Bid-alert emails<br/>Gmail label]
        X[Legacy monthly Excel]
        L[LinkedIn connections<br/>official export]
        W[Website forms / Zapier / n8n<br/>webhook with token]
    end

    subgraph Google_Workspace[Google Workspace - $0]
        AS[Apps Script backend<br/>API, daily trigger, lock]
        GS[(Google Sheet<br/>one tab per table)]
        UI[Web app<br/>mobile-first, single page]
        M[Daily email digest]
    end

    PY[Python converter<br/>run locally] -->|CSV| UI
    X --> PY
    B1 --> AS
    B2 --> AS
    W --> AS
    L -->|CSV| UI
    UI <-->|google.script.run| AS
    AS <--> GS
    AS --> M
    QB[QuickBooks<br/>invoicing, unchanged] -. stays the system of record for invoices .- UI
```

### Data model (one Google Sheet tab per table)

| Table | Key fields | Role |
|---|---|---|
| `Clients` | id, name, contact, status | Accounts |
| `Projects` | id, clientId, service, fee, cost, start, end | One row per engagement. Fee and cost are the usual monthly values. |
| `Project months` | projectId, month, fee, cost | Overrides only: months that differ from usual |
| `Month checks` | month, checked | Monthly close log |
| `Sales leads` | stage, value, cost, billing, nextFollowUp | Pipeline with expected margin |
| `Bids` | source, agency, due, status | Public-sector opportunity feed |
| `To-dos`, `Notes`, `LinkedIn network` | | Activity and contacts |

Monthly, service-line, client and annual figures are all **derived** from this data, never stored.

---

## Metric definitions

| Metric | Definition |
|---|---|
| **Billed** | Sum of project-month fees in the period (agency revenue before direct costs) |
| **Team cost** | Sum of project-month direct costs (freelancers and staff assigned to the project) |
| **Profit** | Billed − Team cost (contribution before overhead) |
| **Margin %** | Profit ÷ Billed |
| **Profit after own costs** | Profit − the agency's own overhead lines (rent, tools, hosting) |
| **Forecast** | Months after the current one: ongoing projects at their usual monthly values |
| **Expected deal margin** | (Quoted price − expected team cost) ÷ quoted price, on open pipeline |
| **Lifetime value** | All-time billed and profit per account, since the first project |
| **vs last year** | Same metric, same client filter, previous calendar year |

---

## Design decisions (and why)

- **Google Sheets + Apps Script instead of a SaaS CRM.**
  - The constraint was **zero budget** and a single non-technical owner.
  - The Sheet stays human-readable, exportable and backed up through version history. There's no vendor lock-in, and the data can move to HubSpot, Pipedrive or Postgres later.
- **Don't rebuild what already works.** Invoicing stays in QuickBooks. An invoices module was built first, then **removed** after the owner said QuickBooks already covers it.
- **Exceptions over data entry.** Storing "usual value + overrides" cuts the monthly typing from every project to only what changed.
- **Show the assumptions.** Name merges and unmatched rows are written to a review file. Differences from the old totals are explained, not hidden.
- **Compliant data collection:**
  - no scraping of sites that forbid it;
  - no automated LinkedIn activity (official export only; messages are drafted, never sent);
  - bids come only from public pages that allow it and from email alerts.
- **Access control:**
  - single access code per device, with a lockout after repeated wrong guesses;
  - webhook token for integrations;
  - everything written to the Sheet is stored as plain text, so input can never become a formula.
  - Client figures are visible only to holders of the code.

---

## Tech stack

| Layer | Tool |
|---|---|
| Backend / API | Google Apps Script (`app/Code.gs`) |
| Database | Google Sheets |
| Frontend | Single-file HTML/CSS/JS web app (`app/Index.html`), no framework, phone-first |
| Scheduling & email | Apps Script time trigger + Gmail |
| Data migration | Python 3 + openpyxl (`tools/excel_to_profit_csv.py`) |
| Integrations | Token-protected webhook (website forms, Zapier, Make, n8n) |
| Cost | **$0/month** on a standard Google account |

---

## Run the demo

The app runs in **demo mode** outside Google: it uses example data saved in your browser's local storage.

```bash
git clone https://github.com/Harins-Portfolio/CuCo-Company.git
cd CuCo-Company
python -m http.server 8765 --directory app
# open http://localhost:8765
```

To deploy it for real on a Google account, follow [`app/SETUP.md`](app/SETUP.md). It takes about 15 minutes: create a Sheet, paste the two files into Apps Script, run setup, then deploy as a web app.

---

## Repository layout

```
app/
  Code.gs            Apps Script backend: API, bid collection, daily digest, bulk import
  Index.html         The web app (Today, Bids, Sales, Clients, Profit, People, To-do)
  SETUP.md           Install, deploy and data-import guide
  BID_SOURCES.md     Bid sources assessed: API, export, email alert or not permitted
  INTEGRATIONS.md    Webhook for website forms and automation tools
tools/
  excel_to_profit_csv.py   Legacy spreadsheet → revenue model migration (with review report)
  build_demo.py            Builds the standalone demo page
deliverables/              Project brief and owner guide
```

Client data, the legacy spreadsheet and the import files are **excluded from the repository** (`.gitignore`).

---

## Impact for the agency

| Before | After |
|---|---|
| A new spreadsheet tab every month, copied, retyped and relinked | A 2-minute monthly check-in: confirm the usual numbers, change only the exceptions |
| Totals that could break silently (`#REF!`, `#NULL!`, cells counted twice) | Totals calculated from the rows every time; differences in the old sheets found and explained |
| No forecast; the year started from zero | Contracted retainers forecast the next 12 months automatically |
| Revenue per client blurred by spelling variants and overhead | One record per client, with annual and lifetime revenue, profit and margin |
| Profit visible only as a monthly total | Margin by client, by service line and by project, with *vs last year* and thin-margin alerts |
| Quotes as loose rows; no pipeline value | A staged pipeline with follow-up reminders, pipeline value and expected margin |
| Bids found by visiting portals by hand | A morning email with scored bids, and one tap to move a bid into the pipeline |
| Website enquiries retyped from email | Enquiries land in the pipeline automatically |
| Client, pipeline and profit data in separate files | One source of truth, on a phone, at $0 a month |

**What it means for the owner:**
- **Time back.** The recurring admin (the monthly sheet, portal checks, retyping enquiries) is either automated or reduced to confirming exceptions.
- **Better decisions.** She can see which clients and service lines actually make money, which projects run on thin margins, and how the year compares with the last, before she renews or prices work.
- **Fewer missed opportunities.** Bids and follow-ups come to her instead of waiting to be found.

## What I'd do next

1. **Team capacity & payouts:** a team list with monthly pay and project assignments, giving utilisation and a payout run (pending the owner's answer on what QuickBooks already covers).
2. **Budget vs actual** for clients with annual budgets per line item.
3. **Multi-currency** (EUR/USD) for European clients.
4. **Win-rate and sales-cycle metrics** once the pipeline has a few months of history.
5. **Migration path** to a dedicated CRM if the team grows. The Sheet tables map one-to-one to CRM objects (Accounts, Deals, Line items).

---

*Built by Nikhil Harins, Business Analyst and RevOps specialist. Example data only: client names and figures are not published.*
