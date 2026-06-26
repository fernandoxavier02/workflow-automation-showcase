<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:1e3a5f,100:0f766e&height=200&section=header&text=Automation%20Hub&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=35&desc=n8n%20%C2%B7%20Make%20%C2%B7%20Zapier%20%E2%80%94%20Back-Office%20Orchestration&descAlignY=55&descSize=16"/>

<p>
  <img src="https://img.shields.io/badge/n8n-1e3a5f?style=for-the-badge&logo=n8n&logoColor=white"/>
  <img src="https://img.shields.io/badge/Make-0f766e?style=for-the-badge&logo=make&logoColor=white"/>
  <img src="https://img.shields.io/badge/Zapier-1e3a5f?style=for-the-badge&logo=zapier&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-0f766e?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Webhooks-1e3a5f?style=for-the-badge&logo=webhooks&logoColor=white"/>
</p>

<p>
  <img src="https://img.shields.io/badge/Status-Showcase-0f766e?style=flat-square"/>
  <img src="https://img.shields.io/badge/Data-100%25%20Synthetic-1e3a5f?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-Proprietary-1e3a5f?style=flat-square"/>
</p>

</div>

---

> **Type:** Architectural technical showcase  
> **Status:** Proprietary production system · This showcase contains an educational prototype  
> **Author:** Fernando Xavier  
> **Domain:** Business Process Automation · Finance & Back-Office Operations  
> **License:** Proprietary — All rights reserved. Showcase for professional portfolio evaluation only.

---

*As a finance & operations leader, I designed and ran back-office automations in production across n8n, Make, and Zapier. This showcase demonstrates the problem mastery and the business outcome — the production workflows are proprietary and confidential.*

---

## 🎯 The Business Problem

Mid and large companies drown in repetitive back-office tasks. The same handful of operations repeat thousands of times a month:

- **Invoice intake & routing** — invoices arrive by email, portal, and webhook, then have to be classified and sent to the right queue
- **Multi-step approvals** — purchases above a threshold need a human signature, often across several approvers
- **Cross-system sync** — the same record has to live in the ERP, in spreadsheets, in the CRM, and in email
- **Status notifications** — someone has to tell finance, the requester, and the vendor what happened
- **Recurring reconciliation triggers** — month-end and daily jobs that nobody should have to start by hand

**The gap:** done manually, this work is slow, error-prone, and leaves **no audit trail**. People copy-paste between systems, invoices sit in inboxes, approvals stall, and there is no single record of who did what and when.

---

## 🏗️ The Solution

A portfolio of orchestrated automations where **each tool is used where it is strongest** — n8n for self-hosted, complex branching logic with privacy/on-prem requirements; Make for visual mid-complexity scenarios; Zapier for fast SaaS triggers. The recurring patterns are: `webhook → transform → route → notify`, scheduled syncs, human-in-the-loop approval gates, and retry/error handling with a dead-letter queue.

### Core Capabilities

| Module | Description | Impact |
|---|---|---|
| **Invoice Intake & Routing** | Webhook/email ingestion, normalize, classify, and route each invoice by vendor and amount | ~70% straight-through, no human touch |
| **Multi-step Approval (human-in-the-loop)** | Threshold-based approval gates with reminders and escalation | approval cycle cut by 60% |
| **Cross-system Sync (ERP ↔ Sheets ↔ CRM)** | Keep the same record consistent across ERP, spreadsheets, and CRM | zero manual re-keying |
| **Notification Fan-out** | One event triggers Slack + email notifications to all stakeholders | 100% of events notified |
| **Scheduled Reconciliation Trigger** | Cron-driven jobs that kick off daily/monthly reconciliation automatically | no jobs forgotten |
| **Error Handling & Retry** | Automatic retry with backoff and a dead-letter queue for failures | <1% events lost |

> *Impact figures are illustrative showcase values (synthetic data), not audited client numbers.*

### Tool Selection Matrix

| Scenario | Best tool | Why |
|---|---|---|
| Complex branching logic | **n8n** | Full control flow, code nodes, and self-hosted execution |
| On-prem / data privacy | **n8n** | Self-hosted — sensitive finance data never leaves your network |
| Quick SaaS connect | **Zapier** | Largest connector catalog, fastest time-to-first-zap |
| Cost at scale (high volume) | **n8n** | Self-hosted runs are not billed per operation |
| Custom code nodes | **n8n** / **Make** | n8n runs JavaScript/Python; Make has inline functions; Zapier is more limited |
| Visual mid-complexity scenarios | **Make** | Clear visual canvas with routers and iterators for non-developers |

---

## 📈 Results

### Finance Automation — visual workflow across n8n, Make & Zapier
![Finance Automation — visual workflow across n8n, Make & Zapier](assets/screenshots/01-automation-hub-workflow.png)

### Automation Hub — executions & success-rate dashboard
![Automation Hub — executions & success-rate dashboard](assets/screenshots/02-automation-hub-dashboard.png)

> *Figures mirror the product dashboard and are illustrative showcase values (synthetic data), not audited client numbers. See [RESULTS.md](./RESULTS.md) for the full case narrative.*

> **Dashboard snapshot:** 56 active automations · 12,458 executions/month · 98.6% success rate · 320h saved/month · 156 failures/month.

| Metric | Before | After | Improvement |
|---|---|---|---|
| Hours spent/month on manual routing | 360h | 40h | ~320h saved/month |
| Manual touches per invoice | 5 | 1 | 80% |
| Processing success rate | 92% | 98.6% | +6.6 pp |
| Approval cycle time | 3 days | 4 hours | 94% |

**Platform mix (this period):** n8n 45.2% · Make 33.1% · Zapier 21.7%

```
Hours on manual ops:  █████████████████░░░  -89%
Manual touches:       ████████████████░░░░  -80%
Failure rate:         ████████████████░░░░  -83%
Approval cycle time:  ██████████████████░░  -94%
```

---

## 🏛️ Architecture

See [ARCHITECTURE.md](./ARCHITECTURE.md) for the full diagram, the expanded tool-selection matrix, and the architectural decision records.

```
┌──────────────┐      ┌───────────────────────────┐      ┌──────────────────┐
│   Triggers   │      │       Orchestrator        │      │   Integrations   │
│  · Webhook   │─────►│   n8n · Make · Zapier     │─────►│  · ERP           │
│  · Email     │      │   normalize → classify    │      │  · Google Sheets │
│  · Schedule  │      │   → route → notify        │      │  · CRM           │
│  · API       │      │                           │      │  · Email / Slack │
└──────────────┘      └─────────────┬─────────────┘      └──────────────────┘
                                    │
                       ┌────────────▼────────────┐
                       │   Sinks & Audit Log     │
                       │   · Approval queue      │
                       │   · Exception queue     │
                       │   · Dead-letter + retry │
                       │   · Immutable audit log │
                       └─────────────────────────┘
```

---

## 🧪 Educational Prototype

A pure-Python prototype (standard library only) that demonstrates the core orchestration engine on 100% synthetic data:

- **Normalize** — sanitize a raw inbound event into a canonical shape
- **Classify** — tag by amount and purchase-order presence
- **Route** — send to ERP auto-post, approval queue, or exception queue by rules
- **Summarize** — counts by destination, % auto-routed, human-approval queue, notifications fired

```bash
cd prototype
python main.py
python tests/test_engine.py
```

See [DEMO.md](./DEMO.md) for prerequisites and a description of the synthetic data.

---

## ⚠️ Legal Notice

**© 2026 Fernando Xavier. All rights reserved.**

The production system is proprietary, commercially licensed, and confidential. This repository contains only high-level architectural documentation, sanitized narratives, an educational prototype with 100% fictitious data, and synthetically generated images.

Reproduction, distribution, or commercial use of the production code is prohibited.

---

<details>
<summary><sub>Technical stack (for technical reviewers)</sub></summary>

- **Orchestration:** n8n (self-hosted) · Make · Zapier
- **Patterns:** webhook → transform → route → notify · scheduled syncs · human-in-the-loop approval gates · retry + dead-letter
- **Integrations:** ERP · Google Sheets · CRM · Email · Slack
- **Prototype:** Python 3.11 standard library (no third-party runtime dependencies)
- **Reliability:** idempotency keys · exponential backoff · dead-letter queue · immutable audit log

</details>

---

## 📬 Contact

**Fernando Xavier**  
Finance Executive & AI Solutions Architect · Founder @ FX Studio AI  
São Paulo, BR · PT / EN (C2) / ES (C1)  

[LinkedIn](https://linkedin.com/in/fernandoxavier02) · contato@fxstudioai.com · [fxstudioai.com](https://fxstudioai.com)

---

<div align="center">
<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:1e3a5f,100:0f766e&height=100&section=footer"/>
</div>
