"""Command-line interface for portfolio analysis."""

from __future__ import annotations

import argparse
import json
from decimal import Decimal

from .core import analyze_holdings, format_money, format_percent, load_holdings_csv


def main() -> int:
    """Run the asset analyzer CLI."""

    parser = argparse.ArgumentParser(
        description="Analyze portfolio holdings from a CSV file."
    )
    parser.add_argument("csv_file", help="Path to holdings CSV file")
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Report output format (default: markdown)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of largest holdings to show in markdown output",
    )
    args = parser.parse_args()

    analysis = analyze_holdings(load_holdings_csv(args.csv_file))
    if args.format == "json":
        print(_to_json(analysis))
    else:
        print(_to_markdown(analysis, args.top))
    return 0


def _to_json(analysis) -> str:
    payload = {
        "total_value": analysis.total_value,
        "total_cost": analysis.total_cost,
        "total_gain": analysis.total_gain,
        "total_return_rate": analysis.total_return_rate,
        "allocation_by_class": analysis.allocation_by_class,
        "allocation_by_currency": analysis.allocation_by_currency,
        "weights_by_symbol": analysis.weights_by_symbol,
        "concentration_hhi": analysis.concentration_hhi,
        "holdings": [
            {
                "symbol": holding.symbol,
                "quantity": holding.quantity,
                "price": holding.price,
                "cost_basis": holding.cost_basis,
                "asset_class": holding.asset_class,
                "currency": holding.currency,
                "market_value": holding.market_value,
                "unrealized_gain": holding.unrealized_gain,
                "return_rate": holding.return_rate,
            }
            for holding in analysis.holdings
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default)


def _to_markdown(analysis, top_limit: int) -> str:
    lines = [
        "# Asset Analysis Report",
        "",
        "## Summary",
        "",
        f"- Total value: {format_money(analysis.total_value)}",
        f"- Total cost: {format_money(analysis.total_cost)}",
        f"- Unrealized gain/loss: {format_money(analysis.total_gain)}",
        f"- Total return: {format_percent(analysis.total_return_rate)}",
        f"- Concentration HHI: {format_percent(analysis.concentration_hhi)}",
        "",
        "## Allocation by Asset Class",
        "",
    ]
    lines.extend(_weight_lines(analysis.allocation_by_class))
    lines.extend(["", "## Allocation by Currency", ""])
    lines.extend(_weight_lines(analysis.allocation_by_currency))
    lines.extend(["", "## Top Holdings", ""])
    lines.append("| Symbol | Class | Value | Weight | Gain/Loss | Return |")
    lines.append("| --- | --- | ---: | ---: | ---: | ---: |")

    for holding in analysis.top_holdings(max(top_limit, 0)):
        weight = analysis.weights_by_symbol[holding.symbol]
        lines.append(
            "| "
            f"{holding.symbol} | {holding.asset_class} | "
            f"{format_money(holding.market_value)} | {format_percent(weight)} | "
            f"{format_money(holding.unrealized_gain)} | {format_percent(holding.return_rate)} |"
        )
    return "\n".join(lines)


def _weight_lines(weights: dict[str, Decimal]) -> list[str]:
    return [f"- {name}: {format_percent(weight)}" for name, weight in weights.items()]


def _json_default(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


if __name__ == "__main__":
    raise SystemExit(main())
