"""Engine - Workflow Automation Orchestration Prototype.

Pure functions that mirror the production webhook -> transform -> route -> notify
pattern. No third-party dependencies, no side effects: every function takes data
in and returns data out, so the same logic is trivially testable.
"""

from collections import defaultdict
from decimal import Decimal
from typing import List
from models import InboundEvent, RoutingRule, RoutedAction, OrchestrationSummary


# --- Business thresholds (single source of truth) ---------------------------
AUTO_APPROVE_LIMIT = Decimal("1000")   # below this, low-touch auto-post
STANDARD_LIMIT = Decimal("10000")      # below this, auto-post; above needs approval
DEFAULT_CURRENCY = "USD"


def build_routing_rules() -> List[RoutingRule]:
    """Routing tiers, evaluated in ascending order of amount ceiling."""
    return [
        RoutingRule("Low-value auto-post", AUTO_APPROVE_LIMIT, "erp-auto-post", False),
        RoutingRule("Standard auto-post", STANDARD_LIMIT, "erp-auto-post", False),
        RoutingRule("High-value approval", Decimal("Infinity"), "approval-queue", True),
    ]


def normalize(event: InboundEvent) -> InboundEvent:
    """Sanitize a raw inbound event into a canonical shape."""
    return InboundEvent(
        id=event.id,
        source=event.source.strip().lower(),
        vendor=event.vendor.strip().upper(),
        amount=Decimal(event.amount).quantize(Decimal("0.01")),
        currency=(event.currency or DEFAULT_CURRENCY).strip().upper(),
        has_po=bool(event.has_po),
        received_at=event.received_at,
    )


def classify(event: InboundEvent) -> str:
    """Tag the event so downstream routing and reporting stay aligned."""
    if not event.has_po:
        return "EXCEPTION_NO_PO"
    if event.amount > STANDARD_LIMIT:
        return "HIGH_VALUE"
    if event.amount > AUTO_APPROVE_LIMIT:
        return "STANDARD"
    return "LOW_VALUE"


def route(event: InboundEvent, rules: List[RoutingRule]) -> RoutedAction:
    """Decide destination + notifications for a single normalized event."""
    classification = classify(event)
    notifications: List[str] = []

    if not event.has_po:
        # Missing purchase order -> human-in-the-loop exception path.
        destination = "exception-queue"
        needs_approval = True
        notifications.append(f"slack:#ap-exceptions vendor={event.vendor}")
    else:
        rule = next(r for r in rules if event.amount <= r.max_amount)
        destination = rule.destination
        needs_approval = rule.needs_approval
        if needs_approval:
            notifications.append(f"email:approver vendor={event.vendor}")
        else:
            notifications.append(f"slack:#ap-posted vendor={event.vendor}")

    # Every routed event also writes to the immutable audit log.
    notifications.append(f"audit-log:event#{event.id}")

    return RoutedAction(
        event_id=event.id,
        vendor=event.vendor,
        amount=event.amount,
        classification=classification,
        destination=destination,
        needs_approval=needs_approval,
        notifications=notifications,
    )


def summarize(actions: List[RoutedAction]) -> OrchestrationSummary:
    """Aggregate routed actions into orchestration KPIs."""
    by_destination: defaultdict = defaultdict(int)
    by_classification: defaultdict = defaultdict(int)
    auto_routed = 0
    needs_human_approval = 0
    notifications_fired = 0

    for a in actions:
        by_destination[a.destination] += 1
        by_classification[a.classification] += 1
        if a.needs_approval:
            needs_human_approval += 1
        else:
            auto_routed += 1
        notifications_fired += len(a.notifications)

    total = len(actions)
    pct = (Decimal(auto_routed) / Decimal(total) * 100) if total else Decimal("0")

    return OrchestrationSummary(
        total_events=total,
        by_destination=dict(by_destination),
        by_classification=dict(by_classification),
        auto_routed=auto_routed,
        needs_human_approval=needs_human_approval,
        auto_routed_pct=pct.quantize(Decimal("0.1")),
        notifications_fired=notifications_fired,
    )
