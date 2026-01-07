# Sales & Customer Behavior Analytics Dashboard (Cohort + RFM + KPIs)

This project demonstrates an end-to-end analytics workflow used in enterprise teams:
- SQL-based KPI calculations
- Cohort retention analysis
- RFM customer segmentation
- BI-ready exports for Power BI/Tableau

## Tech Stack
SQL, Python, pandas, numpy

## Quickstart
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/00_generate_sales_data.py
python src/01_etl_clean_transform.py
python src/02_cohort_analysis.py
python src/03_rfm_segmentation.py
