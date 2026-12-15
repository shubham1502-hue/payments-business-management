from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "payments_monthly_data_sample.csv"
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["month"] = pd.to_datetime(df["month"])
    df["region"] = df["region"].fillna("Unknown")
    return df


def safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Undefined ratios remain missing rather than becoming zero or infinity."""
    return numerator.div(denominator.where(denominator > 0))


def add_margin(report: pd.DataFrame) -> pd.DataFrame:
    report["modeled_operating_contribution"] = report["gross_revenue"] - report["operating_cost"]
    report["modeled_operating_margin"] = safe_ratio(
        report["modeled_operating_contribution"], report["gross_revenue"]
    )
    return report


def build_kpis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    if df.empty:
        raise ValueError("Merchant portfolio is empty.")
    if df[["merchant_id", "month"]].isna().any().any() or df.duplicated(["merchant_id", "month"]).any():
        raise ValueError("Expected unique, non-null merchant-month records.")
    df = df.copy()
    for column in ("gross_revenue", "operating_cost", "budget_revenue", "transaction_volume", "chargebacks", "sla_breaches"):
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if df[column].isna().any() or not df[column].map(lambda x: 0 <= x < float("inf")).all():
            raise ValueError(f"Invalid non-negative finite values in {column}.")
    for column in ("transaction_volume", "chargebacks", "sla_breaches"):
        if (df[column] % 1 != 0).any():
            raise ValueError(f"{column} must contain whole counts.")
    if (df["chargebacks"] > df["transaction_volume"]).any():
        raise ValueError("Chargebacks cannot exceed transaction counts in this synthetic cohort.")
    monthly = (
        df.groupby("month")
        .agg(
            gross_revenue=("gross_revenue", "sum"),
            operating_cost=("operating_cost", "sum"),
            budget_revenue=("budget_revenue", "sum"),
            transaction_volume=("transaction_volume", "sum"),
            chargebacks=("chargebacks", "sum"),
            sla_breaches=("sla_breaches", "sum"),
        )
        .reset_index()
        .sort_values("month")
    )
    monthly["revenue_growth_mom"] = safe_ratio(monthly["gross_revenue"].diff(), monthly["gross_revenue"].shift())
    add_margin(monthly)
    monthly["cost_to_income_ratio"] = safe_ratio(monthly["operating_cost"], monthly["gross_revenue"])
    monthly["chargeback_rate"] = safe_ratio(monthly["chargebacks"], monthly["transaction_volume"])
    monthly["budget_variance"] = monthly["gross_revenue"] - monthly["budget_revenue"]
    monthly["budget_variance_pct"] = safe_ratio(monthly["budget_variance"], monthly["budget_revenue"])

    regional = (
        df.groupby("region")
        .agg(
            gross_revenue=("gross_revenue", "sum"),
            operating_cost=("operating_cost", "sum"),
            transaction_volume=("transaction_volume", "sum"),
            sla_breaches=("sla_breaches", "sum"),
        )
        .reset_index()
        .sort_values("gross_revenue", ascending=False)
    )
    add_margin(regional)
    regional["revenue_share"] = safe_ratio(regional["gross_revenue"], pd.Series(regional["gross_revenue"].sum(), index=regional.index))

    merchant = (
        df.groupby(["merchant_id", "merchant_segment", "region"])
        .agg(
            gross_revenue=("gross_revenue", "sum"),
            operating_cost=("operating_cost", "sum"),
            budget_revenue=("budget_revenue", "sum"),
            sla_breaches=("sla_breaches", "sum"),
            chargebacks=("chargebacks", "sum"),
            transaction_volume=("transaction_volume", "sum"),
        )
        .reset_index()
    )
    merchant["budget_variance_pct"] = (
        safe_ratio(merchant["gross_revenue"] - merchant["budget_revenue"], merchant["budget_revenue"])
    )
    merchant["chargeback_rate"] = safe_ratio(merchant["chargebacks"], merchant["transaction_volume"])
    add_margin(merchant)
    underperformers = merchant.sort_values(["budget_variance_pct", "sla_breaches"], ascending=[True, False], na_position="last").head(10)
    sla_alerts = merchant[(merchant["sla_breaches"] > 0) & (merchant["sla_breaches"] >= merchant["sla_breaches"].quantile(0.90))]

    return {
        "monthly_kpis": monthly,
        "regional_summary": regional,
        "merchant_summary": merchant,
        "top_underperforming_merchants": underperformers,
        "sla_alerts": sla_alerts,
    }


def format_pct(value: float) -> str:
    return "N/A" if pd.isna(value) else f"{value:.2%}"


def write_reports(reports: dict[str, pd.DataFrame]) -> None:
    for name, report in reports.items():
        report.to_csv(REPORTS_DIR / f"{name}.csv", index=False)

    latest = reports["monthly_kpis"].iloc[-1]
    summary = [
        "# Payments Business KPI Executive Summary",
        "",
        f"Latest month: {latest['month'].date()}",
        f"Gross revenue: {latest['gross_revenue']:.2f}",
        f"MoM revenue growth: {format_pct(latest['revenue_growth_mom'])}",
        f"Cost-to-income ratio: {format_pct(latest['cost_to_income_ratio'])}"
        , f"Modeled operating contribution: {latest['modeled_operating_contribution']:.2f}"
        , f"Modeled operating margin: {format_pct(latest['modeled_operating_margin'])}",
        f"Chargeback rate: {format_pct(latest['chargeback_rate'])}",
        f"Budget variance: {latest['budget_variance']:.2f} ({format_pct(latest['budget_variance_pct'])})",
        f"SLA breaches: {int(latest['sla_breaches'])}",
        "",
        "Synthetic data; modeled operating contribution is revenue less included costs, not audited profit. SLA counts measure burden, not a breach rate. Use the reports to formulate follow-up questions.",
    ]
    (REPORTS_DIR / "executive_summary.md").write_text("\n".join(summary), encoding="utf-8")


if __name__ == "__main__":
    data = load_data()
    reports = build_kpis(data)
    write_reports(reports)
    print(f"Reports generated in {REPORTS_DIR}")
