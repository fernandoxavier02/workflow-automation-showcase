"""Models - Workflow Automation Orchestration Prototype."""

from dataclasses import dataclass, field
from typing import List, Dict
from decimal import Decimal


@dataclass
class InboundEvent:
    id: int
    source: str  # webhook, email, api
    vendor: str
    amount: Decimal
    currency: str
    has_po: bool  # purchase order present
    received_at: str  # YYYY-MM-DD


@dataclass
class RoutingRule:
    name: str
    max_amount: Decimal  # inclusive upper bound this tier covers
    destination: str  # downstream queue / system
    needs_approval: bool


@dataclass
class RoutedAction:
    event_id: int
    vendor: str
    amount: Decimal
    classification: str  # LOW_VALUE, STANDARD, HIGH_VALUE, EXCEPTION_NO_PO
    destination: str
    needs_approval: bool
    notifications: List[str] = field(default_factory=list)


@dataclass
class OrchestrationSummary:
    total_events: int
    by_destination: Dict[str, int]
    by_classification: Dict[str, int]
    auto_routed: int
    needs_human_approval: int
    auto_routed_pct: Decimal
    notifications_fired: int
