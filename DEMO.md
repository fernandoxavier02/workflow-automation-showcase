# Demo — Automation Hub Orchestration Prototype

---

## Prerequisites

- Python 3.11+

No third-party packages are needed to run the prototype — it uses only the
Python standard library. `pytest` is listed in `prototype/requirements.txt`
only as an optional test runner; the tests also run standalone.

---

## How to Run

```bash
cd prototype
python main.py
python tests/test_engine.py
```

---

## What the Prototype Does

### Pre-loaded synthetic data

120 fictitious inbound invoice events generated with a fixed random seed
(`random.seed(42)`), so every run is identical. Each event has:

- A source: `webhook`, `email`, or `api`
- A synthetic vendor (Vendor Alpha … Vendor Foxtrot)
- An amount skewed toward small values (mode ~$1,200, capped at $25,000)
- A purchase-order flag — ~18% of events deliberately arrive without a PO
- A received date inside 2026

### Pipeline stages

The prototype runs the same `webhook → transform → route → notify` loop used in
production:

1. **Normalize** — clean each raw event into a canonical shape (trim vendor, default currency, round amount)
2. **Classify** — tag as `LOW_VALUE`, `STANDARD`, `HIGH_VALUE`, or `EXCEPTION_NO_PO`
3. **Route** — send to `erp-auto-post`, `approval-queue`, or `exception-queue` by rules
4. **Summarize** — counts by destination, % auto-routed, human-approval queue size, and notifications fired

The output prints a clean orchestration summary: totals, routes, the
human-approval queue (top items by amount), and a sample of notifications fired.

---

## Limitations vs. Production

| Capability | Prototype | Production |
|---|---|---|
| Trigger source | Synthetic in-memory events | Live webhooks, email inboxes, cron |
| Orchestrator | Pure Python functions | n8n (self-hosted) · Make · Zapier |
| Integrations | Printed notification strings | Real ERP, Sheets, CRM, Email, Slack |
| Approval gate | Counted in summary | Interactive human-in-the-loop with reminders |
| Idempotency | Not modeled | Idempotency keys on every write |
| Failure handling | Not modeled | Retry with backoff + dead-letter queue |
| Audit log | Notification string | Immutable, queryable audit trail |
