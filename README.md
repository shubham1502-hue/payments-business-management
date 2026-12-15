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

Ratios use aggregate numerators and denominators; undefined ratios remain missing. First-period growth is unavailable. Modeled contribution is not audited net profit and excludes any costs outside the dataset. SLA breach counts indicate burden, not the probability of breach; an eligible service-event denominator is absent. Merchant rankings are investigation cues, not proven root causes.

## Reproduce

```sh
python -m pip install -r requirements.txt
python src/kpi_engine.py
python -m unittest discover -s tests -v
```

Use the checked-in synthetic sample or regenerate it with `python src/generate_merchant_data.py`.

Reports are generated locally in `reports/`: monthly KPIs, regional summary, merchant summary, budget underperformance, SLA alerts and an executive summary. Inspect the underlying values before deciding whether to investigate pricing, cost allocation or operational capacity. Avoid using private merchant data in public forks.

This project complements [transaction analytics](https://github.com/shubham1502-hue/fintech-transaction-analytics-monitoring-system) and [Founder OS](https://github.com/shubham1502-hue/founder-os). It is not an employer implementation or a claim about actual payments companies.
