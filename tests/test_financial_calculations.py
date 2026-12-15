import pandas as pd
import unittest
from src.kpi_engine import build_kpis


def sample():
    return pd.DataFrame([
        dict(merchant_id=1, merchant_segment="SME", region="India", month=pd.Timestamp("2025-01-01"), gross_revenue=100, operating_cost=60, budget_revenue=125, transaction_volume=1000, chargebacks=5, sla_breaches=2),
        dict(merchant_id=2, merchant_segment="SME", region="India", month=pd.Timestamp("2025-01-01"), gross_revenue=300, operating_cost=150, budget_revenue=300, transaction_volume=3000, chargebacks=3, sla_breaches=0),
    ])


class FinancialCalculationTests(unittest.TestCase):
    def test_aggregate_ratios_and_margin(self):
        r = build_kpis(sample())
        m = r["monthly_kpis"].iloc[0]
        self.assertAlmostEqual(m["modeled_operating_contribution"], 190)
        self.assertAlmostEqual(m["modeled_operating_margin"], 190/400)
        self.assertAlmostEqual(m["chargeback_rate"], 8/4000)
        self.assertAlmostEqual(m["budget_variance_pct"], -25/425)
        self.assertTrue(pd.isna(m["revenue_growth_mom"]))
        self.assertAlmostEqual(r["regional_summary"].iloc[0]["modeled_operating_margin"], 190/400)
        self.assertAlmostEqual(r["merchant_summary"].set_index("merchant_id").loc[1,"modeled_operating_margin"], .4)

    def test_undefined_ratios(self):
        d = sample().head(1).copy()
        d[["gross_revenue", "budget_revenue", "transaction_volume", "chargebacks", "sla_breaches"]] = 0
        r = build_kpis(d)
        m = r["monthly_kpis"].iloc[0]
        for name in ["modeled_operating_margin", "chargeback_rate", "budget_variance_pct", "cost_to_income_ratio"]:
            self.assertTrue(pd.isna(m[name]))
        self.assertTrue(r["sla_alerts"].empty)

    def test_duplicate_grain(self):
        d = sample()
        with self.assertRaisesRegex(ValueError, "unique"):
            build_kpis(pd.concat([d, d], ignore_index=True))
