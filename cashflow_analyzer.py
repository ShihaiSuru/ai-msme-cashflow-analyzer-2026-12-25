#!/usr/bin/env python3
"""
AI MSME Cashflow Analyzer — Starter Script
========================================

Practical demo for Indian MSME founders.
Analyzes sample UPI-style transactions and open invoices to produce:
- Current cash position
- 4-week forecast
- Runway estimate
- Simple action suggestions (TReDS, collections, credit readiness)

Extend this with real data sources (Account Aggregator, GSTN, bank statements)
and lightweight ML for better pattern detection.
"""

from datetime import datetime, timedelta
from typing import List, Dict

# ---------------------------------------------------------------------------
# Sample data representing a typical small Indian MSME (values in INR)
# ---------------------------------------------------------------------------

OPENING_CASH = 245_000

# Recent UPI / bank movements (positive = inflow, negative = outflow)
TRANSACTIONS: List[Dict] = [
    {"date": "2026-12-18", "amount": 180_000, "type": "inflow", "desc": "Customer payment - Invoice #INV-1042"},
    {"date": "2026-12-19", "amount": -45_000, "type": "outflow", "desc": "Raw material supplier"},
    {"date": "2026-12-20", "amount": 95_000, "type": "inflow", "desc": "UPI collection - Retail sales"},
    {"date": "2026-12-21", "amount": -32_000, "type": "outflow", "desc": "Staff salaries (partial)"},
    {"date": "2026-12-22", "amount": -18_500, "type": "outflow", "desc": "GST liability payment"},
    {"date": "2026-12-23", "amount": 120_000, "type": "inflow", "desc": "Customer payment - Invoice #INV-1045"},
    {"date": "2026-12-24", "amount": -28_000, "type": "outflow", "desc": "Rent + utilities"},
]

# Open receivables (expected collection dates)
OPEN_INVOICES: List[Dict] = [
    {"invoice": "INV-1048", "amount": 210_000, "due": "2026-12-30", "age_days": 12, "customer": "ABC Traders"},
    {"invoice": "INV-1049", "amount": 165_000, "due": "2027-01-05", "age_days": 5, "customer": "XYZ Retail"},
    {"invoice": "INV-1050", "amount": 95_000, "due": "2026-12-28", "age_days": 18, "customer": "Local Distributor"},
    {"invoice": "INV-1035", "amount": 140_000, "due": "2026-12-10", "age_days": 45, "customer": "Delayed Corp"},  # Overdue
]

# Expected fixed outflows for next 4 weeks
WEEKLY_FIXED_OUTFLOWS = 85_000  # rent, salaries, utilities, etc.


def calculate_current_cash(opening: float, txns: List[Dict]) -> float:
    """Sum opening cash + all recorded transactions."""
    return opening + sum(t["amount"] for t in txns)


def forecast_inflows(invoices: List[Dict], weeks: int = 4) -> List[float]:
    """
    Simple deterministic forecast:
    - Collect invoices due within the horizon (assume 90% collection rate for on-time, 60% for overdue)
    - Spread remaining expected collections evenly
    """
    weekly_inflows = [0.0] * weeks
    today = datetime(2026, 12, 25)

    for inv in invoices:
        due = datetime.strptime(inv["due"], "%Y-%m-%d")
        days_ahead = (due - today).days
        week_idx = min(max(days_ahead // 7, 0), weeks - 1)

        # Collection probability
        prob = 0.60 if inv["age_days"] >= 45 else 0.90
        expected = inv["amount"] * prob

        weekly_inflows[week_idx] += expected

    # Add a small recurring UPI retail inflow assumption
    for i in range(weeks):
        weekly_inflows[i] += 70_000

    return weekly_inflows


def generate_report() -> None:
    """Print a clear, founder-friendly cash-flow snapshot."""
    current_cash = calculate_current_cash(OPENING_CASH, TRANSACTIONS)
    inflows = forecast_inflows(OPEN_INVOICES)
    outflows = [WEEKLY_FIXED_OUTFLOWS] * 4

    print("=" * 55)
    print("   MSME AI Cash-Flow Analyzer  |  Snapshot 25 Dec 2026")
    print("=" * 55)
    print(f"Current cash balance     : ₹{current_cash:,.0f}")
    print()

    print("4-Week Forecast:")
    print("-" * 55)
    print(f"{'Week':<8} {'Inflows':>12} {'Outflows':>12} {'Net':>12} {'Closing':>12}")
    print("-" * 55)

    running = current_cash
    total_in = 0
    total_out = 0
    for i in range(4):
        net = inflows[i] - outflows[i]
        running += net
        total_in += inflows[i]
        total_out += outflows[i]
        print(f"Week {i+1:<3} ₹{inflows[i]:>10,.0f} ₹{outflows[i]:>10,.0f} ₹{net:>10,.0f} ₹{running:>10,.0f}")

    print("-" * 55)
    print(f"Totals     ₹{total_in:>10,.0f} ₹{total_out:>10,.0f}")
    print()

    # Simple runway (assuming average weekly burn)
    avg_weekly_burn = total_out / 4
    runway_weeks = current_cash / avg_weekly_burn if avg_weekly_burn > 0 else float("inf")
    print(f"Estimated runway         : {runway_weeks:.1f} weeks (at current fixed outflows)")

    # Overdue flag
    overdue = [inv for inv in OPEN_INVOICES if inv["age_days"] >= 45]
    if overdue:
        overdue_total = sum(inv["amount"] for inv in overdue)
        print(f"Overdue invoices (≥45 days): ₹{overdue_total:,.0f} — consider TReDS discounting")

    # Action suggestion
    min_closing = min(
        current_cash + sum(inflows[:k+1]) - sum(outflows[:k+1])
        for k in range(4)
    )
    if min_closing < 100_000:
        suggestion = "Liquidity gap risk: Moderate — accelerate collections or explore short-term credit / TReDS."
    else:
        suggestion = "Liquidity gap risk: Low — maintain current operations; monitor delayed payers."

    print()
    print("Suggested action:")
    print(f"  {suggestion}")
    print("=" * 55)
    print("\nTip: Replace the sample lists with real bank/UPI/GST data for live insights.")
    print("This script is intentionally simple — ideal starting point for AI enhancements.")


if __name__ == "__main__":
    generate_report()
