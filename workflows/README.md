# Sanitized Workflow Exports

This folder holds **sanitized** exports of representative production automations,
provided for portfolio review only. They illustrate structure and patterns — not
the full production logic.

| File | Tool | What it shows |
|---|---|---|
| `n8n-invoice-routing.sanitized.json` | n8n | Webhook → Classify → Switch (route by vendor/amount) → Post to ERP → Slack/Email notify |
| `make-blueprint.sanitized.json` | Make | Webhook trigger → Google Sheets row → HTTP to ERP → Slack notify |
| `zapier-zaps.md` | Zapier | Three representative Zaps (trigger / filter / action) described in plain text |

## Sanitization rules applied

- Every credential, token, webhook ID, and connection reference is replaced with `REDACTED`.
- Every external URL is replaced with a placeholder such as `<your-erp-endpoint>`.
- No real vendor, client, or company names appear anywhere.
- The JSON files are valid and importable in structure, but will not run until you
  supply your own credentials and endpoints.

> These exports are illustrative. The complete production workflows are
> proprietary and confidential.
