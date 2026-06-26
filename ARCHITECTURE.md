# Architecture — Automation Hub Orchestration

---

## 1. Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                 TRIGGERS                                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Webhook   │  │    Email    │  │  Schedule   │  │     API / Manual    │ │
│  │  (invoice)  │  │  (inbox)    │  │   (cron)    │  │      (backfill)     │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
└─────────┼────────────────┼────────────────┼────────────────────┼────────────┘
          └────────────────┴────────────────┴────────────────────┘
                                    │
                    ┌───────────────▼────────────────┐
                    │      ORCHESTRATOR LAYER          │
                    │   n8n  ·  Make  ·  Zapier        │
                    │  ┌────────┐ ┌────────┐ ┌───────┐ │
                    │  │Normalize│ │Classify│ │ Route │ │
                    │  └────────┘ └────────┘ └───────┘ │
                    │  ┌────────────────────────────┐  │
                    │  │  Idempotency key check     │  │
                    │  └────────────────────────────┘  │
                    └───────────────┬────────────────┘
                                    │
┌───────────────────────────────────▼─────────────────────────────────────────┐
│                              INTEGRATIONS                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐         │
│  │   ERP    │ │  Google  │ │   CRM    │ │  Email   │ │  Slack   │         │
│  │ (post)   │ │  Sheets  │ │ (update) │ │ (notify) │ │ (notify) │         │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘         │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                    ┌───────────────▼────────────────┐
                    │         SINKS & AUDIT            │
                    │  · Approval queue (human gate)   │
                    │  · Exception queue (no PO / fail)│
                    │  · Dead-letter + retry (backoff) │
                    │  · Immutable audit log           │
                    └─────────────────────────────────┘
```

The core loop is `webhook → transform → route → notify`. Every event is checked
against an idempotency key before any downstream system is touched, and every
routed event writes one line to an immutable audit log.

---

## 2. Routing Rules (Business Logic)

| Domain | Rule | Example |
|---|---|---|
| **Low-value** | Auto-post when amount ≤ threshold and a PO exists | ≤ $1,000 → `erp-auto-post` |
| **Standard** | Auto-post when amount ≤ standard limit and a PO exists | ≤ $10,000 → `erp-auto-post` |
| **High-value** | Escalate to a human approver | > $10,000 → `approval-queue` |
| **Missing PO** | Send to exception queue regardless of amount | no PO → `exception-queue` |
| **Failure** | Retry with backoff, then dead-letter | 3 retries → `dead-letter` |

---

## 3. Tool Selection Matrix (Expanded)

| Scenario | n8n | Make | Zapier | Recommendation |
|---|---|---|---|---|
| **Complex branching logic** | Excellent (code nodes, switches) | Good (routers) | Limited (paths) | **n8n** |
| **On-prem / data privacy** | Self-hosted | Cloud only | Cloud only | **n8n** |
| **Quick SaaS connect** | Good | Good | Excellent (largest catalog) | **Zapier** |
| **Cost at scale (high volume)** | Flat (self-hosted) | Per-operation | Per-task | **n8n** |
| **Custom code nodes** | JavaScript / Python | Inline functions | Code by Zapier (limited) | **n8n** |
| **Visual mid-complexity** | Good | Excellent (clean canvas) | Good | **Make** |
| **Time-to-first-automation** | Medium (setup) | Fast | Fastest | **Zapier** |

The portfolio deliberately mixes all three: n8n is the backbone for sensitive,
high-volume, branch-heavy finance flows; Make handles mid-complexity visual
scenarios; Zapier covers quick SaaS triggers where a connector already exists.

---

## 4. Architectural Decision Records (ADRs)

### ADR-001 — Self-hosted n8n for sensitive finance data
**Context:** Invoice and ERP data is confidential and, in some jurisdictions, cannot leave the company network.
**Decision:** Run the backbone orchestrations on self-hosted n8n; use cloud tools (Make, Zapier) only for non-sensitive SaaS triggers.
**Consequence:** Sensitive payloads never traverse a third-party cloud; trade-off is that the team owns hosting, upgrades, and monitoring of the n8n instance.

### ADR-002 — Idempotency keys to avoid double-posting
**Context:** Webhooks can fire more than once, and retries can re-deliver the same invoice; double-posting to the ERP is a financial error.
**Decision:** Derive a deterministic idempotency key per event (e.g., vendor + invoice number + amount) and check it before any write to a downstream system.
**Consequence:** Re-delivered events are detected and skipped; the audit log records the duplicate without creating a second posting.

### ADR-003 — Dead-letter queue and retry policy
**Context:** Downstream systems (ERP, CRM, mail) have transient outages; a single failure must not silently drop an invoice.
**Decision:** Wrap external calls in retry with exponential backoff (e.g., 3 attempts); after the final failure, move the event to a dead-letter queue for human review instead of discarding it.
**Consequence:** Transient failures self-heal; permanent failures are visible and recoverable, never lost.
