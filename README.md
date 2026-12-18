<div align="center">

# 📊 Sales Analytics Pipeline

**End-to-end retail sales analytics: data cleaning, KPIs, automated insights, a PDF report and an interactive dashboard.**

[![CI](https://github.com/WhisperVoidXAI/sales-analytics-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/WhisperVoidXAI/sales-analytics-pipeline/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![pandas](https://img.shields.io/badge/pandas-2.x-150458)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## Overview

One command turns the raw **Superstore** dataset (9,994 order lines, 2015–2018) into:

- a cleaned, validated dataset with derived features (margin, shipping days, month)
- **9 KPIs** and breakdowns by category, sub-category, region, segment and product
- **plain-language business insights** generated from the data
- **6 publication-quality charts**
- a multi-page **PDF report** ([sample](outputs/report/sales_report.pdf))
- CSV tables and a `kpis.json` for other tools

An interactive **Streamlit dashboard** and an **EDA notebook** use the same package, so every view
shows the same numbers.

## Key findings

| Metric | Value |
|---|---|
| Total sales | **$2,297,201** |
| Total profit | **$286,397** (12.5% margin) |
| Orders / customers | 5,009 / 793 |
| Average order value | $458.61 |
| Sales growth in 2018 | **+20.4%** |

- **Technology** is the largest and most profitable category (36% of sales, 17.4% margin).
  **Furniture** sells almost as much but keeps only a **2.5%** margin.
- **Tables, Bookcases and Supplies** lose money — $22K in combined losses.
- **Every discount above 20% loses money**: margin falls from +11.6% (11–20%) to −10% (21–30%) and
  −119% (>50%). Capping discounts at 20% is the single clearest lever for profit.
- **West** leads sales; **Central** has the weakest margin (7.9%).
- **November** is the strongest month, **February** the weakest.

<p align="center">
  <img src="outputs/charts/category_performance.png" width="49%">
  <img src="outputs/charts/discount_vs_margin.png" width="49%">
  <img src="outputs/charts/subcategory_profit.png" width="49%">
  <img src="outputs/charts/monthly_sales.png" width="49%">
</p>

## Quick start

```bash
git clone https://github.com/WhisperVoidXAI/sales-analytics-pipeline.git
cd sales-analytics-pipeline
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m sales_analytics            # run the full pipeline → outputs/
streamlit run dashboard.py           # open the interactive dashboard
```

CLI options:

```bash
python -m sales_analytics --data path/to/sales.csv --output reports/ --quiet
```

Any CSV with the Superstore columns works; missing columns are reported with a clear error.

## Dashboard

- Filters: date range, region, segment, category
- KPI cards with year-over-year growth
- Monthly trend with 3-month moving average
- Category, region, sub-category profit and discount-impact charts (Plotly)
- Top-products table and **CSV export** of the filtered data

## Project structure

```
sales-analytics-pipeline/
├── sales_analytics/
│   ├── data.py          # load, validate schema, clean, derive features
│   ├── analysis.py      # KPIs, breakdowns, discount impact, trend, insights
│   ├── charts.py        # Matplotlib charts (headless)
│   ├── report.py        # ReportLab PDF report
│   ├── pipeline.py      # orchestrates everything, writes outputs/
│   └── __main__.py      # CLI
├── dashboard.py         # Streamlit app
├── notebooks/analysis.ipynb
├── data/superstore.csv
├── outputs/             # charts, report, kpis.json (tables/ is generated)
└── tests/               # pytest on synthetic data
```

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

## License

[MIT](LICENSE). The Superstore dataset is a public sample dataset used for demonstration.

---

<div dir="rtl">

### نبذة بالعربية

مشروع تحليل مبيعات متكامل: تنظيف البيانات والتحقق منها، حساب مؤشرات الأداء، استخراج رؤى تجارية تلقائيًا،
رسوم بيانية احترافية، تقرير PDF، ولوحة تفاعلية بـ Streamlit مع فلاتر. أبرز نتيجة: كل خصم أعلى من 20% يحقق
خسارة، وفئة الأثاث هامش ربحها 2.5% فقط رغم مبيعاتها الكبيرة.

</div>
