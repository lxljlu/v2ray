from decimal import Decimal
import tempfile
import unittest

from asset_analyzer.core import Holding, analyze_holdings, load_holdings_csv


class PortfolioAnalysisTests(unittest.TestCase):
    def test_analyze_holdings_calculates_totals_and_weights(self):
        analysis = analyze_holdings(
            [
                Holding("AAPL", Decimal("2"), Decimal("200"), Decimal("150"), "Stock"),
                Holding("BND", Decimal("10"), Decimal("10"), Decimal("11"), "Bond"),
            ]
        )

        self.assertEqual(analysis.total_value, Decimal("500"))
        self.assertEqual(analysis.total_cost, Decimal("410"))
        self.assertEqual(analysis.total_gain, Decimal("90"))
        self.assertEqual(analysis.allocation_by_class["Stock"], Decimal("0.8"))
        self.assertEqual(analysis.allocation_by_class["Bond"], Decimal("0.2"))
        self.assertEqual(analysis.top_holdings(1)[0].symbol, "AAPL")

    def test_load_holdings_csv_parses_optional_defaults(self):
        with tempfile.NamedTemporaryFile("w+", suffix=".csv", delete=False) as file_obj:
            file_obj.write("symbol,quantity,price,cost_basis\nmsft,3,100,80\n")
            file_obj.flush()

            holdings = load_holdings_csv(file_obj.name)

        self.assertEqual(len(holdings), 1)
        self.assertEqual(holdings[0].symbol, "MSFT")
        self.assertEqual(holdings[0].asset_class, "Unclassified")
        self.assertEqual(holdings[0].currency, "USD")

    def test_load_holdings_csv_rejects_missing_required_column(self):
        with tempfile.NamedTemporaryFile("w+", suffix=".csv", delete=False) as file_obj:
            file_obj.write("symbol,quantity,price\nMSFT,3,100\n")
            file_obj.flush()

            with self.assertRaisesRegex(ValueError, "cost_basis"):
                load_holdings_csv(file_obj.name)


if __name__ == "__main__":
    unittest.main()
