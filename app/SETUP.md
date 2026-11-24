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
2. Go back to the Sheet. You'll see tabs *Clients, Sales leads, To-dos, Invoices, Notes, Bids, LinkedIn network*, and a pop-up with:
   - **Access code**: what the owner types once per device.
   - **Webhook token**: for integrations (`INTEGRATIONS.md`). Keep it private.

Setup also schedules the **daily bid check at about 7am**.

## 3. Publish the app

1. **Deploy → New deployment** → ⚙ **Web app**. *Execute as:* **Me**. *Who has access:* **Anyone**.
2. **Deploy** → copy the **Web app URL** (ends in `/exec`).

## 4. Test it (10 minutes)

- On your phone, open the URL → enter the code.
- Add a possible client with today's follow-up. Tap **Done**. Add a client and an invoice, then tap **Paid**. Check the rows appear in the Sheet.
- Sheet menu **CuCo Office → Check for new bids now**. Then open the **Bids** tab and the Sheet's *Bids* tab. Urban League RFPs that aren't closed appear there, along with any bid-alert emails from the last 14 days. On 23 Nov all Urban League RFPs were closed, so an empty result is normal.
- Delete your test rows.

## 5. Bid alerts → this account

Follow `BID_SOURCES.md` → *Email alerts: what has to be true*. Quick test: forward one real bid-alert email to this account, label it `cuco-bids`, and run **Check for new bids now**.

## 6. Daily email digest (optional, recommended)

Sheet menu **CuCo Office → Set email for the daily bid digest…** and enter the owner's email. When new matching bids are found each morning, she gets a short email listing them. If nothing new matches, no email is sent.

## 7. Import her LinkedIn connections

LinkedIn only lets the account owner download connections, so this is the one step that needs **her for 2 minutes** (the instructions are in Spanish in `deliverables/03-message-to-owner.md`):

1. She requests the file: LinkedIn → **Me → Settings & Privacy → Data privacy → Get a copy of your data → Connections → Request archive**.
2. She forwards you LinkedIn's email, or the `Connections.csv` file.
3. In the app: **People → LinkedIn network → Import LinkedIn connections** → choose the file. 9,000 people take about a minute. Re-importing later skips people already there.

**Don't** use browser extensions or tools that scrape LinkedIn or send messages automatically. That breaks LinkedIn's rules and can get her account restricted. The app writes the message for each person; she sends it herself.

## 8. Fill it in and hand over

- Add the clients, open sales and unpaid invoices you know about.
- Send her `deliverables/03-message-to-owner.md`.

## Changing the app later

Edit the code in Apps Script → **Deploy → Manage deployments** → ✏ → *Version:* **New version** → **Deploy**. The link stays the same.

## Good to know

| Topic | Detail |
|---|---|
| Lost or leaked code | Sheet menu **CuCo Office → Make a new access code** |
| Wrong guesses | 10 wrong codes lock the app for 10 minutes |
| Backups | **File → Version history** in the Sheet, or download a copy |
| Editing data directly | Fine to fix typos in the Sheet. Don't rename tabs or header rows |
| LinkedIn network size | Loads only when *People → LinkedIn network* is opened. 9,000 people is fine |
| Google limits (free account) | The daily check uses 1 page request and up to 40 emails a day, far below Google's free quotas |
