"""Deterministic pricing & fee calculation engine for MarginStack.

Matches the exact client-side JavaScript logic in assets/calculator.js so
server-rendered SEO tables, meta descriptions, and live interactive sliders
always agree to the cent.
"""

from __future__ import annotations
from typing import Any


def calculate_platform_cost(
    platform: dict[str, Any],
    category: dict[str, Any],
    val_a: float,
    val_b: float,
) -> dict[str, Any]:
    """Calculate optimal tier, monthly cost, net take-home, and effective rate."""
    mode = category["mode"]

    if mode == "subscribers":
        subscribers = max(1.0, float(val_a))
        price = max(1.0, float(val_b))
        gross_revenue = subscribers * price
        transactions = subscribers
    elif mode == "revenue":
        gross_revenue = max(1.0, float(val_a))
        avg_price = max(1.0, float(val_b))
        transactions = max(1.0, round(gross_revenue / avg_price))
    elif mode == "automation":
        runs = max(1.0, float(val_a))
        steps = max(2.0, float(val_b))
        unit_type = platform.get("billing_unit", "make_ops")
        if unit_type == "zapier_tasks":
            units_needed = runs * max(1.0, steps - 1.0)
            unit_label = "tasks"
        elif unit_type == "n8n_executions":
            units_needed = runs
            unit_label = "workflow runs"
        else:
            units_needed = runs * steps
            unit_label = "operations"

        best: dict[str, Any] | None = None
        for tier in platform["tiers"]:
            extra = max(0.0, units_needed - float(tier["included_units"]))
            overage_cost = (extra / 1000.0) * float(tier["overage_per_1k"])
            fixed_cost = float(tier["monthly_fee"])
            total_cost = fixed_cost + overage_cost
            candidate = {
                "platform_id": platform["id"],
                "platform_name": platform["name"],
                "mode": mode,
                "tier_name": tier["name"],
                "fixed_cost": round(fixed_cost, 2),
                "platform_fee": round(overage_cost, 2),
                "processing_fee": 0.0,
                "total_monthly_cost": round(total_cost, 2),
                "total_annual_cost": round(total_cost * 12.0, 2),
                "three_year_cost": round(total_cost * 36.0, 2),
                "units_needed": int(round(units_needed)),
                "unit_label": unit_label,
                "gross_revenue": 0.0,
                "net_monthly": 0.0,
                "effective_rate_pct": 0.0,
                "transactions": int(round(runs)),
            }
            if best is None or candidate["total_monthly_cost"] < best["total_monthly_cost"]:
                best = candidate
        assert best is not None
        return best
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    best = None
    for tier in platform["tiers"]:
        fixed_cost = float(tier["monthly_fee"])
        plat_fee = gross_revenue * (float(tier["platform_pct"]) / 100.0) + transactions * float(tier["platform_fixed"])
        proc_fee = gross_revenue * (float(tier["processing_pct"]) / 100.0) + transactions * float(tier["processing_fixed"])
        total_cost = fixed_cost + plat_fee + proc_fee
        net_monthly = max(0.0, gross_revenue - total_cost)
        eff_rate = (total_cost / gross_revenue) * 100.0 if gross_revenue > 0 else 0.0
        candidate = {
            "platform_id": platform["id"],
            "platform_name": platform["name"],
            "mode": mode,
            "tier_name": tier["name"],
            "fixed_cost": round(fixed_cost, 2),
            "platform_fee": round(plat_fee, 2),
            "processing_fee": round(proc_fee, 2),
            "total_monthly_cost": round(total_cost, 2),
            "total_annual_cost": round(total_cost * 12.0, 2),
            "three_year_cost": round(total_cost * 36.0, 2),
            "gross_revenue": round(gross_revenue, 2),
            "net_monthly": round(net_monthly, 2),
            "effective_rate_pct": round(eff_rate, 2),
            "transactions": int(round(transactions)),
            "units_needed": 0,
            "unit_label": "sales",
        }
        if best is None or candidate["total_monthly_cost"] < best["total_monthly_cost"]:
            best = candidate

    assert best is not None
    return best


def rank_category_platforms(
    platforms: list[dict[str, Any]],
    category: dict[str, Any],
    val_a: float,
    val_b: float,
) -> list[dict[str, Any]]:
    """Return platforms in category sorted from lowest monthly cost to highest."""
    results = [calculate_platform_cost(p, category, val_a, val_b) for p in platforms]
    results.sort(key=lambda r: (r["total_monthly_cost"], r["platform_name"]))
    highest = max((r["total_monthly_cost"] for r in results), default=0.0)
    lowest = min((r["total_monthly_cost"] for r in results), default=0.0)
    for idx, res in enumerate(results):
        res["rank"] = idx + 1
        res["annual_savings_vs_worst"] = round((highest - res["total_monthly_cost"]) * 12.0, 2)
        res["annual_extra_vs_best"] = round((res["total_monthly_cost"] - lowest) * 12.0, 2)
    return results


def find_breakeven_summary(
    plat_a: dict[str, Any],
    plat_b: dict[str, Any],
    category: dict[str, Any],
) -> str:
    """Scan across the category's primary slider range to explain where A beats B."""
    inp_a = category["input_a"]
    default_b = float(category["input_b"]["default"])
    min_a = float(inp_a["min"])
    max_a = float(inp_a["max"])
    points = 80
    step = (max_a - min_a) / points

    cheaper_at_start = None
    crossover_val = None

    for i in range(points + 1):
        curr_a = min_a + step * i
        res_a = calculate_platform_cost(plat_a, category, curr_a, default_b)
        res_b = calculate_platform_cost(plat_b, category, curr_a, default_b)
        diff = res_a["total_monthly_cost"] - res_b["total_monthly_cost"]
        if abs(diff) < 0.01:
            winner = "tie"
        elif diff < 0:
            winner = plat_a["name"]
        else:
            winner = plat_b["name"]

        if cheaper_at_start is None and winner != "tie":
            cheaper_at_start = winner
        elif cheaper_at_start is not None and winner != "tie" and winner != cheaper_at_start and crossover_val is None:
            crossover_val = curr_a

    unit = inp_a["unit"]
    if crossover_val is not None:
        if unit == "USD":
            formatted_x = f"${int(round(crossover_val, -2)):,}/mo"
        else:
            formatted_x = f"{int(round(crossover_val, -1)):,} {unit}/mo"
        other = plat_b["name"] if cheaper_at_start == plat_a["name"] else plat_a["name"]
        return (
            f"Below ~{formatted_x}, {cheaper_at_start} has the lower total monthly cost. "
            f"Once you pass ~{formatted_x}, {other} becomes cheaper and widens your annual savings as you scale."
        )

    res_mid_a = calculate_platform_cost(plat_a, category, float(inp_a["default"]), default_b)
    res_mid_b = calculate_platform_cost(plat_b, category, float(inp_a["default"]), default_b)
    if abs(res_mid_a["total_monthly_cost"] - res_mid_b["total_monthly_cost"]) < 1.0:
        return (
            f"{plat_a['name']} and {plat_b['name']} have nearly identical transaction fee structures across standard tiers, "
            f"so your choice comes down to features, tax handling, and ecosystem fit."
        )
    always_winner = plat_a["name"] if res_mid_a["total_monthly_cost"] < res_mid_b["total_monthly_cost"] else plat_b["name"]
    always_loser = plat_b["name"] if always_winner == plat_a["name"] else plat_a["name"]
    annual_diff = abs(res_mid_a["total_annual_cost"] - res_mid_b["total_annual_cost"])
    return (
        f"Across the standard operating range, {always_winner} consistently costs less than {always_loser}—"
        f"saving roughly ${annual_diff:,.0f}/year at typical volume."
    )
