# Payments Business Management Command Center

Independent, synthetic case study on connecting merchant economics, budget performance and operational risk to a monthly payments business review.

## Decision questions

- Which segments or merchants require follow-up on modeled operating contribution?
- Where does revenue diverge from budget?
- Which merchants account for chargebacks and SLA breach burden?

## Data and metric definitions

The sample represents one row per merchant per month. Transaction volume is a simulated **count**, not GMV. Revenue and included operating costs are illustrative currency amounts. The generator uses a simplified per-transaction revenue factor, not a measured percentage-of-GMV take rate.

| Metric | Calculation |
| --- | --- |
| Modeled operating contribution | Gross revenue less included operating cost |
| Modeled operating margin | Contribution / gross revenue |
| Chargeback rate | Chargeback count / transaction count |
| Budget variance | Actual gross revenue less budget revenue |
| Budget variance % | Budget variance / budget revenue |
| Cost-to-income ratio | Operating cost / gross revenue |

Ratios use aggregate numerators and denominators; undefined ratios remain missing. Dates are grouped by calendar month. Missing segments and regions appear as `Unknown` so grouped totals retain all merchants. Growth is unavailable for the first month, after a missing month or when prior revenue is zero. Modeled contribution is not audited net profit and excludes any costs outside the dataset. SLA breach counts indicate burden, not the probability of breach; an eligible service-event denominator is absent. Merchant rankings are investigation cues, not proven root causes.

## June 2025 decision

On the synthetic sample, June revenue beat budget by 36.57 (0.034%) while declining 0.43% from May. Included costs fell by 876.05, lifting modeled contribution by 408.17 to 44,530.44. The portfolio recorded 22,475 chargebacks across 9,642,384 transactions (0.233%). A small budget beat alone gives little reason to change prices.

Finance should verify merchant mix and cost allocation before treating the margin gain as repeatable. Operations should obtain eligible service volumes for the 201 SLA breaches. Compare breach rates within similar portfolios and check chargeback timing before changing staffing.

## Reproduce

```sh
python -m pip install -r requirements.txt
python src/kpi_engine.py
python -m unittest discover -s tests -v
```

Use the checked-in synthetic sample or regenerate it with `python src/generate_merchant_data.py`.

Reports are generated locally in `reports/`: monthly KPIs, regional summary, merchant summary, budget underperformance, SLA alerts and an executive summary. Inspect the underlying values before deciding whether to investigate pricing, cost allocation or operational capacity. Avoid using private merchant data in public forks.

This project complements [transaction analytics](https://github.com/shubham1502-hue/fintech-transaction-analytics-monitoring-system). It is not an employer implementation or a claim about actual payments companies.
