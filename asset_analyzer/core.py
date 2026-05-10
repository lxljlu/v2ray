"""Core portfolio analysis routines.

The module intentionally uses only the Python standard library so the program
can run in small environments without installing third-party packages.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Iterable

MONEY_QUANT = Decimal("0.01")
PERCENT_QUANT = Decimal("0.01")


@dataclass(frozen=True)
class Holding:
    """One asset position in a portfolio."""

    symbol: str
    quantity: Decimal
    price: Decimal
    cost_basis: Decimal
    asset_class: str = "Unclassified"
    currency: str = "USD"

    @property
    def market_value(self) -> Decimal:
        """Current value of the position."""

        return self.quantity * self.price

    @property
    def total_cost(self) -> Decimal:
        """Total acquisition cost of the position."""

        return self.quantity * self.cost_basis

    @property
    def unrealized_gain(self) -> Decimal:
        """Unrealized profit or loss for the position."""

        return self.market_value - self.total_cost

    @property
    def return_rate(self) -> Decimal:
        """Return rate for the position.

        Returns zero when cost is zero to avoid division-by-zero surprises in
        reports.
        """

        if self.total_cost == 0:
            return Decimal("0")
        return self.unrealized_gain / self.total_cost


@dataclass(frozen=True)
class PortfolioAnalysis:
    """Computed portfolio-level metrics."""

    holdings: tuple[Holding, ...]
    total_value: Decimal
    total_cost: Decimal
    total_gain: Decimal
    total_return_rate: Decimal
    allocation_by_class: dict[str, Decimal]
    allocation_by_currency: dict[str, Decimal]
    weights_by_symbol: dict[str, Decimal]
    concentration_hhi: Decimal

    def top_holdings(self, limit: int = 5) -> tuple[Holding, ...]:
        """Return the largest holdings by market value."""

        return tuple(
            sorted(self.holdings, key=lambda holding: holding.market_value, reverse=True)[
                :limit
            ]
        )


def analyze_holdings(holdings: Iterable[Holding]) -> PortfolioAnalysis:
    """Analyze a collection of holdings.

    Args:
        holdings: Asset positions to analyze.

    Raises:
        ValueError: If no holdings are supplied.
    """

    positions = tuple(holdings)
    if not positions:
        raise ValueError("at least one holding is required")

    total_value = sum((holding.market_value for holding in positions), Decimal("0"))
    total_cost = sum((holding.total_cost for holding in positions), Decimal("0"))
    total_gain = total_value - total_cost
    total_return_rate = total_gain / total_cost if total_cost else Decimal("0")

    allocation_by_class = _group_weights(
        ((holding.asset_class, holding.market_value) for holding in positions), total_value
    )
    allocation_by_currency = _group_weights(
        ((holding.currency, holding.market_value) for holding in positions), total_value
    )
    weights_by_symbol = _group_weights(
        ((holding.symbol, holding.market_value) for holding in positions), total_value
    )
    concentration_hhi = sum(weight * weight for weight in weights_by_symbol.values())

    return PortfolioAnalysis(
        holdings=positions,
        total_value=total_value,
        total_cost=total_cost,
        total_gain=total_gain,
        total_return_rate=total_return_rate,
        allocation_by_class=allocation_by_class,
        allocation_by_currency=allocation_by_currency,
        weights_by_symbol=weights_by_symbol,
        concentration_hhi=concentration_hhi,
    )


def load_holdings_csv(path: str | Path) -> tuple[Holding, ...]:
    """Load holdings from a CSV file.

    Required columns are ``symbol``, ``quantity``, ``price``, and
    ``cost_basis``. Optional columns are ``asset_class`` and ``currency``.
    """

    csv_path = Path(path)
    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError("CSV file must contain a header row")

        required = {"symbol", "quantity", "price", "cost_basis"}
        missing = required.difference(reader.fieldnames)
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(sorted(missing))}")

        holdings = []
        for row_number, row in enumerate(reader, start=2):
            symbol = (row.get("symbol") or "").strip().upper()
            if not symbol:
                raise ValueError(f"row {row_number}: symbol is required")

            holdings.append(
                Holding(
                    symbol=symbol,
                    quantity=_parse_decimal(row.get("quantity"), row_number, "quantity"),
                    price=_parse_decimal(row.get("price"), row_number, "price"),
                    cost_basis=_parse_decimal(
                        row.get("cost_basis"), row_number, "cost_basis"
                    ),
                    asset_class=(row.get("asset_class") or "Unclassified").strip()
                    or "Unclassified",
                    currency=(row.get("currency") or "USD").strip().upper() or "USD",
                )
            )

    if not holdings:
        raise ValueError("CSV file must contain at least one holding")
    return tuple(holdings)


def format_money(value: Decimal) -> str:
    """Format a Decimal as a two-decimal money-like string."""

    return str(value.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP))


def format_percent(rate: Decimal) -> str:
    """Format a Decimal rate as a percentage string."""

    return f"{(rate * 100).quantize(PERCENT_QUANT, rounding=ROUND_HALF_UP)}%"


def _parse_decimal(value: str | None, row_number: int, column: str) -> Decimal:
    if value is None or value.strip() == "":
        raise ValueError(f"row {row_number}: {column} is required")
    try:
        parsed = Decimal(value.strip())
    except InvalidOperation as exc:
        raise ValueError(f"row {row_number}: {column} must be a number") from exc
    if parsed < 0:
        raise ValueError(f"row {row_number}: {column} cannot be negative")
    return parsed


def _group_weights(items: Iterable[tuple[str, Decimal]], total: Decimal) -> dict[str, Decimal]:
    grouped: dict[str, Decimal] = {}
    for key, value in items:
        grouped[key] = grouped.get(key, Decimal("0")) + value

    if total == 0:
        return {key: Decimal("0") for key in sorted(grouped)}
    return {key: grouped[key] / total for key in sorted(grouped)}
