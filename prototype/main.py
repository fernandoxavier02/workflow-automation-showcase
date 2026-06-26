"""Main - Workflow Automation Orchestration Prototype."""

import random
from decimal import Decimal
from models import InboundEvent
from engine import build_routing_rules, normalize, route, summarize


def generate_seed_data() -> list[InboundEvent]:
    """Generate 100% synthetic inbound invoice events (deterministic)."""
    vendors = [
        "Vendor Alpha",
        "Vendor Bravo",
        "Vendor Charlie",
        "Vendor Delta",
        "Vendor Echo",
        "Vendor Foxtrot",
    ]
    sources = ["webhook", "email", "api"]

    random.seed(42)
    events = []

    for i in range(120):
        # Invoice amounts are heavily skewed toward small values (mode ~1,200),
        # with a long tail of large invoices that must escalate to approval.
        amount = Decimal(str(round(random.triangular(50, 25000, 1200), 2)))
        events.append(InboundEvent(
            id=i + 1,
            source=random.choice(sources),
            vendor=random.choice(vendors),
            amount=amount,
            currency="USD",
            has_po=random.random() > 0.18,  # ~18% arrive without a purchase order
            received_at=f"2026-{random.randint(1, 5):02d}-{random.randint(1, 28):02d}",
        ))
    return events


def main():
    print("=" * 70)
    print("Automation Hub Orchestration Engine - Prototype")
    print("=" * 70)

    rules = build_routing_rules()
    events = generate_seed_data()

    # webhook -> transform (normalize) -> route -> notify
    actions = [route(normalize(e), rules) for e in events]
    result = summarize(actions)

    print("\n>>> Overview")
    print(f"    Total events ingested : {result.total_events}")
    print(f"    Auto-routed           : {result.auto_routed} ({result.auto_routed_pct}%)")
    print(f"    Human approval queue  : {result.needs_human_approval}")
    print(f"    Notifications fired   : {result.notifications_fired}")

    print("\n>>> Routes (by destination)")
    for dest, count in sorted(result.by_destination.items(), key=lambda x: -x[1]):
        print(f"    {dest:18} | {count:4} events")

    print("\n>>> Classification")
    for label, count in sorted(result.by_classification.items(), key=lambda x: -x[1]):
        print(f"    {label:18} | {count:4} events")

    print("\n>>> Human-approval queue (Top 5 by amount)")
    pending = sorted(
        (a for a in actions if a.needs_approval),
        key=lambda a: a.amount, reverse=True,
    )[:5]
    for a in pending:
        print(f"    [{a.classification:16}] {a.vendor:16} | $ {a.amount:>12,.2f} -> {a.destination}")

    print("\n>>> Sample notifications fired")
    for a in actions[:4]:
        for n in a.notifications:
            print(f"    event#{a.event_id:<4} | {n}")

    print("\n" + "=" * 70)
    print("Prototype execution completed successfully.")
    print("=" * 70)


if __name__ == "__main__":
    main()
