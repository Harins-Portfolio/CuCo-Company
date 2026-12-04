# CuCo Office: Setup (~45 minutes)

Everything here is free. You need a Google account and a computer.

## 0. Decide which Google account runs it

That account holds CuCo's data **and** its Gmail is where the bid-alert emails are read (see `BID_SOURCES.md`).

| Option | Pros | Cons |
|---|---|---|
| **A. CuCo's / the owner's Google account** (best) | Bid alerts are probably already in that inbox; CuCo owns the data | Needs her (or her login) for 30 minutes once |
| **B. A new free Gmail you create, e.g. "CuCo Office"** | No owner time for setup | She must forward bid-alert emails to it once (a Gmail filter); hand the account to CuCo at the end |

Don't use your personal account for real client data you'll take with you when the internship ends.

## 1. Create the Sheet and paste the code

1. Go to **sheets.new**. Name the sheet `CuCo Office – data`.
2. Menu **Extensions → Apps Script**. Rename the project (top left) to `CuCo Office`.
3. In `Code.gs`, delete everything and paste the contents of [`Code.gs`](Code.gs).
4. Click **+** next to *Files* → **HTML** → name it `Index` (no `.html`). Paste [`Index.html`](Index.html).
5. Click ⚙ **Project Settings** → tick **Show "appsscript.json" manifest file**. Open `appsscript.json` and paste [`appsscript.json`](appsscript.json).
6. Click 💾 **Save**.

## 2. Run setup once

This happens in the **Apps Script editor** (the tab that opened from *Extensions → Apps Script*), not in the spreadsheet. Two ways, pick one:

- **Easiest (from the spreadsheet):** reload the spreadsheet tab (F5) and wait about 10 seconds. A new menu, **CuCo Office**, appears at the end of the menu bar, after *Help*. Click **CuCo Office → Set up CuCo Office (run once)**.
- **From the editor:** in the Apps Script tab, open `Code.gs`. Just above the code is a bar with **▷ Run**, **Debug** and a dropdown showing a function name. Pick **`setup`** in that dropdown, then click **▷ Run**. If you don't see the bar, click **Editor** (the `< >` icon) in the left sidebar first.

Then:

1. Google asks for permissions: the Sheet, Gmail (to read bid alerts), sending email (the daily digest), external pages (the Urban League list) and triggers. You'll see "Google hasn't verified this app". That's normal for your own script: **Advanced → Go to CuCo Office (unsafe) → Allow**.
2. Go back to the Sheet. You'll see tabs *Clients, Sales leads, To-dos, Notes, Bids, Projects, Project months, LinkedIn network* (an old *Invoices* tab may also be there: invoicing is in QuickBooks, so the app no longer uses it), and a pop-up with:
   - **Access code**: what the owner types once per device.
   - **Webhook token**: for integrations (`INTEGRATIONS.md`). Keep it private.

Setup also schedules the **daily bid check at about 7am**.

## 3. Publish the app

1. **Deploy → New deployment** → ⚙ **Web app**. *Execute as:* **Me**. *Who has access:* **Anyone**.
2. **Deploy** → copy the **Web app URL** (ends in `/exec`).

## 4. Test it (10 minutes)

- On your phone, open the URL → enter the code.
- Add a possible client with today's follow-up. Tap **Done**. Tap **+ Add → Client project**, enter a monthly fee and team cost, and check that it shows in **Profit**. Check the rows appear in the Sheet.
- Sheet menu **CuCo Office → Check for new bids now**. Then open the **Bids** tab and the Sheet's *Bids* tab. Urban League RFPs that aren't closed appear there, along with any bid-alert emails from the last 14 days. On 23 Nov all Urban League RFPs were closed, so an empty result is normal.
- Delete your test rows.

## 5. Bid alerts → this account

Follow `BID_SOURCES.md` → *Email alerts: what has to be true*. Quick test: forward one real bid-alert email to this account, label it `cuco-bids`, and run **Check for new bids now**.

## 6. Daily email digest (optional, recommended)

Sheet menu **CuCo Office → Set email for the daily bid digest…** and enter the owner's email. When new matching bids are found each morning, she gets a short email listing them. If nothing new matches, no email is sent.

## 7. Import her LinkedIn connections

LinkedIn only lets the account owner download connections, so this is the one step that needs **her for 2 minutes** (the instructions are in Spanish in `deliverables/03-message-to-owner.md`):

1. She requests the file: LinkedIn → **Me → Settings & Privacy → Data privacy → Get a copy of your data → Connections → Request archive**.
2. She downloads the archive from LinkedIn's email (the link only works while she's logged in) and sends you the `.zip`, or just `Connections.csv` from inside it.
3. In the app: **People → LinkedIn network → Import LinkedIn connections** → choose the file. 9,000 people take about a minute. Re-importing later skips people already there.

**Don't** use browser extensions or tools that scrape LinkedIn or send messages automatically. That breaks LinkedIn's rules and can get her account restricted. The app writes the message for each person; she sends it herself.

## 8. Fill it in and hand over

- Add the clients and open sales you know about. Load her project figures (section 9).
- Send her `deliverables/CuCo-Office-Documentacion.pdf`.

## 9. Profit tab: load her monthly project Excel

The **Profit** tab replaces her monthly Excel: each project is entered **once** (client, service, monthly fee, team cost, start month, end month if it has one), and every month, year and client total is calculated from that. Nothing is typed into totals, so they can't break. Months after the current month show as a forecast.

To bring in what she already has:

1. On your computer: `python tools/excel_to_profit_csv.py "Proyectos 2025-2026.xlsx" deliverables/private/cuco-proyectos-2026.csv 2026`. It prints the billed and team cost per month: compare them with her sheets.
2. In the app: **Profit → Import from Excel** → choose the CSV. Clients are matched by name (accents and capitals ignored), so importing again updates instead of duplicating.
3. Delete the CSV afterwards, or keep it only in `deliverables/private/` (it's in `.gitignore`). It holds confidential client figures: never email it around or put it in a shared link.

**History (2024–2025).** `python tools/excel_to_profit_csv.py "Proyectos 2025-2026.xlsx" deliverables/private/cuco-proyectos-2024-2026.csv 2024-2026`, then import that file the same way. It can go on top of the 2026 import: 2026 rows come out identical, so nothing is duplicated. This adds the 2024 and 2025 year tabs and the "vs last year" figures.
- Client-name rules (which Excel names are the same client) go in `tools/client_aliases.py`, which is kept out of git because it holds real client names. Start from `tools/client_aliases_example.py`.
- The converter also writes `…-review.txt` next to the CSV: which Excel names it grouped under one client (e.g. *Catalogo ACME*, *Stickers ACME* → ACME), and the rows that have an amount but no name, which are left out. Go through it with the owner; she can rename clients in the app afterwards (projects stay linked).
- Nov–Dec 2023 have no team-cost column, so those months would show a 100% margin. Leave 2023 out unless she wants it (`2023-2026`).
- Where the app and her sheet differ, it's the sheet's total formulas, not the rows (for example a cell added twice in a total).
- Import **before** she starts using the monthly check-in: the import resets the months it covers.

Day to day:
- **Monthly check-in:** at the start of each month **Today** shows *Check December's numbers*. She taps **Change** for anything different, **Finished** for a project that ended last month, then **All correct**. This replaces copying last month's sheet.
- **New project:** **+ Add → Client project**.
- **A quote with team cost:** in **Sales**, enter the price, the team cost and monthly/one-off. When she marks it **Won**, **Create the client project** opens with everything filled in.
- **A month was different** (extra work, a discount): open the project → tap the month → change it. **Back to the usual numbers** undoes it.
- **A project finished:** open it → **Ends this month**.

**Clients tab.** Client accounts (companies) are in their own **Clients** tab, with what's running now, billed this year and the margin. **People** is only the LinkedIn network. A client's status (working now / no work now) comes from its projects.

## Changing the app later

Edit the code in Apps Script (paste **both** `Code.gs` and `Index.html` when both changed) → **Deploy → Manage deployments** → ✏ → *Version:* **New version** → **Deploy**. The link stays the same. New tabs (*Projects*, *Project months*, *Month checks*) and new columns (*cost*, *billing* in *Sales leads*) are added automatically the first time they're used, so you don't need to run `setup` again.

## Good to know

| Topic | Detail |
|---|---|
| Lost or leaked code | Sheet menu **CuCo Office → Make a new access code** |
| Wrong guesses | 10 wrong codes lock the app for 10 minutes |
| Backups | **File → Version history** in the Sheet, or download a copy |
| Editing data directly | Fine to fix typos in the Sheet. Don't rename tabs or header rows |
| LinkedIn network size | Loads only when *People → LinkedIn network* is opened. 9,000 people is fine |
| Google limits (free account) | The daily check uses 1 page request and up to 40 emails a day, far below Google's free quotas |
