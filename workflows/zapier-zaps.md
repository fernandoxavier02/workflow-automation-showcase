# Zapier Zaps (sanitized)

Representative Zaps used for fast SaaS triggers where a connector already exists.
These are descriptions only — no credentials, webhook URLs, or tokens are included.

---

## Zap 1 — New invoice email → CRM record + Slack ping

- **Trigger:** New Inbound Email matching a label (e.g. `invoices`)
- **Filter:** Only continue if the email has a PDF attachment
- **Action 1:** Create/Update a record in the CRM (vendor, amount, date)
- **Action 2:** Send a Slack message to `#ap-intake` with a link to the record

---

## Zap 2 — New spreadsheet row → ERP post (with guard)

- **Trigger:** New Row in Google Sheets (`Invoices` tab)
- **Filter:** Only continue if `status` is `approved` and `posted` is empty
- **Action 1:** POST to the ERP endpoint (`<your-erp-endpoint>`, auth stored in Zapier, not shown here)
- **Action 2:** Update the same row, set `posted = true`

---

## Zap 3 — Scheduled reconciliation trigger

- **Trigger:** Schedule by Zapier (every weekday at 07:00)
- **Action 1:** POST to the reconciliation webhook (`<your-recon-endpoint>`)
- **Action 2:** Send a digest email to the finance team summarizing what was queued

---

> **Note:** In production, every credential, webhook URL, and token lives in the
> Zapier app's encrypted connection store. Nothing secret is ever committed here.
