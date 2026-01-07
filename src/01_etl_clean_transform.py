from __future__ import annotations
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
PROC.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

def main() -> None:
    sales = pd.read_csv(RAW / "sales.csv")

    sales["order_date"] = pd.to_datetime(sales["order_date"])
    sales = sales.dropna(subset=["customer_id","order_date","amount"])
    sales = sales[sales["amount"] > 0]

    # Add time features
    sales["day"] = sales["order_date"].dt.date
    sales["month"] = sales["order_date"].dt.to_period("M").astype(str)

    sales.to_csv(PROC / "sales_clean.csv", index=False)

    # Daily KPI rollup (BI-ready)
    kpi = sales.groupby("day").agg(
        revenue=("amount","sum"),
        orders=("order_id","count"),
        unique_customers=("customer_id","nunique"),
        aov=("amount","mean")
    ).reset_index()
    kpi["aov"] = kpi["aov"].round(2)
    kpi.to_csv(OUT / "kpi_daily.csv", index=False)

    print("✅ Wrote data/processed/sales_clean.csv")
    print("✅ Wrote outputs/kpi_daily.csv")

if __name__ == "__main__":
    main()
