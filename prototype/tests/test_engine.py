"""Tests - Workflow Automation Orchestration Prototype."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from decimal import Decimal
from models import InboundEvent
from engine import build_routing_rules, normalize, classify, route, summarize


def _event(amount, has_po=True, vendor="vendor alpha", currency="usd"):
    return InboundEvent(
        id=1, source="WEBHOOK", vendor=vendor, amount=Decimal(str(amount)),
        currency=currency, has_po=has_po, received_at="2026-03-10",
    )


def test_normalize_canonicalizes():
    e = normalize(_event(1234.5, vendor="  vendor alpha  ", currency=""))
    assert e.vendor == "VENDOR ALPHA"
    assert e.source == "webhook"
    assert e.currency == "USD"  # blank currency defaults
    assert e.amount == Decimal("1234.50")


def test_classification_tiers():
    assert classify(_event(500)) == "LOW_VALUE"
    assert classify(_event(5000)) == "STANDARD"
    assert classify(_event(50000)) == "HIGH_VALUE"
    assert classify(_event(5000, has_po=False)) == "EXCEPTION_NO_PO"


def test_routing_thresholds():
    rules = build_routing_rules()
    assert route(_event(500), rules).destination == "erp-auto-post"
    assert route(_event(500), rules).needs_approval is False
    assert route(_event(5000), rules).destination == "erp-auto-post"
    assert route(_event(50000), rules).needs_approval is True
    assert route(_event(50000), rules).destination == "approval-queue"


def test_missing_po_goes_to_exception_queue():
    rules = build_routing_rules()
    action = route(_event(5000, has_po=False), rules)
    assert action.destination == "exception-queue"
    assert action.needs_approval is True
    assert any("ap-exceptions" in n for n in action.notifications)


def test_every_action_writes_audit_log():
    rules = build_routing_rules()
    action = route(_event(500), rules)
    assert any(n.startswith("audit-log:") for n in action.notifications)


def test_summary_counts():
    rules = build_routing_rules()
    events = [_event(500), _event(5000), _event(50000), _event(7000, has_po=False)]
    actions = [route(normalize(e), rules) for e in events]
    summary = summarize(actions)
    assert summary.total_events == 4
    assert summary.auto_routed == 2          # two erp-auto-post
    assert summary.needs_human_approval == 2  # high-value + missing-PO
    assert summary.auto_routed_pct == Decimal("50.0")
    assert summary.by_destination["erp-auto-post"] == 2
    assert summary.by_destination["approval-queue"] == 1
    assert summary.by_destination["exception-queue"] == 1
    # each action fires its own notification + one audit-log line
    assert summary.notifications_fired == 8


if __name__ == "__main__":
    test_normalize_canonicalizes()
    print("[PASS] test_normalize_canonicalizes")
    test_classification_tiers()
    print("[PASS] test_classification_tiers")
    test_routing_thresholds()
    print("[PASS] test_routing_thresholds")
    test_missing_po_goes_to_exception_queue()
    print("[PASS] test_missing_po_goes_to_exception_queue")
    test_every_action_writes_audit_log()
    print("[PASS] test_every_action_writes_audit_log")
    test_summary_counts()
    print("[PASS] test_summary_counts")
    print("\n[SUCCESS] All tests passed!")
