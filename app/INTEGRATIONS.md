# CuCo Office: Integrations

CuCo Office has a built-in **webhook**: a private address that other tools can send new leads to. Each lead lands in **Sales → New**, with a follow-up due today, so it shows on the owner's **Today** screen.

**Webhook address:** your Web app URL plus `?token=YOUR_WEBHOOK_TOKEN`

```
https://script.google.com/macros/s/AKfy...xyz/exec?token=YOUR_WEBHOOK_TOKEN
```

The token comes from the Sheet menu **CuCo Office → Show access code & webhook token**. Treat it like a password.

## Fields it accepts

Send them as normal form fields or as JSON. All are optional.

| Field | Goes to |
|---|---|
| `name` | Lead name (or contact person, if `company` is also sent) |
| `company` | Lead name |
| `email`, `phone` | Contact details |
| `message` | Notes |
| `service` | What they need (e.g. "Website") |
| `source` | How they found CuCo (default "Website") |
| `value` | Estimated value in dollars |
| `website` | Leave empty. It's a spam trap: if a bot fills it, the lead is ignored |

## Test it first (after deploying)

```bash
curl -L -X POST "https://script.google.com/macros/s/YOUR_DEPLOYMENT/exec?token=YOUR_WEBHOOK_TOKEN" -H "Content-Type: application/json" -d "{\"name\":\"Test Person\",\"email\":\"test@example.com\",\"message\":\"Testing the webhook\"}"
```

Expected reply: `{"ok":true,"id":"..."}`. A "Test Person" lead appears in the app. Delete it afterwards.

---

## 1. Website contact form (free)

If the website form lets you set where it submits, point it at the webhook. Example HTML:

```html
<form id="cuco-contact">
  <input name="name" placeholder="Your name" required>
  <input name="email" type="email" placeholder="Email" required>
  <input name="phone" placeholder="Phone">
  <textarea name="message" placeholder="How can we help?"></textarea>
  <input name="website" style="display:none" tabindex="-1" autocomplete="off">
  <button>Send</button>
</form>
<script>
document.getElementById('cuco-contact').addEventListener('submit', function (e) {
  e.preventDefault();
  fetch('https://script.google.com/macros/s/YOUR_DEPLOYMENT/exec?token=YOUR_WEBHOOK_TOKEN',
        { method: 'POST', mode: 'no-cors', body: new URLSearchParams(new FormData(this)) });
  this.innerHTML = '<p>Thank you! We will be in touch shortly.</p>';
});
</script>
```

**Trade-off:** a token placed in website code can be seen by anyone who views the page source. The worst case is spam leads. The hidden `website` field filters most bots. If spam appears, make a new webhook token and switch to option 2.

**If the site uses WordPress, Wix or Squarespace forms:** most can send submissions to a webhook URL, either directly or through Zapier or Make (option 2).

## 2. Zapier, Make or n8n (free tiers)

Use this for tools that can't call a webhook themselves, such as Instagram/Facebook lead ads, Calendly bookings or Typeform.

- **Trigger:** e.g. *Facebook Lead Ads → New Lead*, or *Calendly → Invitee Created*.
- **Action:** *Webhooks → POST* to the webhook address. Map `name`, `email`, `phone` and `message`, and set `source` to `Instagram` (or whatever fits).

The token stays hidden inside Zapier/Make, so this route is safer than option 1.

## 3. Reports with Looker Studio (free)

Looker Studio → *Create → Data source → Google Sheets* → pick `CuCo Office – data`. Build monthly charts from the *Invoices* tab (income by month) and *Sales leads* (pipeline by stage). Only worth doing if she asks for reports. The app's Today and Money screens already show the key numbers.

## 4. Moving to a bigger CRM later

If CuCo outgrows this, download each tab as CSV (**File → Download → CSV**) and import into HubSpot (free CRM), Pipedrive or similar. The columns map one-to-one: name, contact, email, phone, stage, value.

## 5. Possible next steps (not built)

| Idea | How | Cost |
|---|---|---|
| Daily email to the owner listing Today's items | Apps Script time-driven trigger + `MailApp` | $0 |
| Follow-up dates added to Google Calendar | Apps Script `CalendarApp` | $0 |
| AI-written follow-up email drafts | An AI API called from Apps Script | Small usage-based cost, so needs her OK |
