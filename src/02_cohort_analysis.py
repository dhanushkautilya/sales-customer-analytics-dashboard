from __future__ import annotations
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

def main() -> None:
    df = pd.read_csv(PROC / "sales_clean.csv")
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M")

    # Cohort month = first purchase month
    first = df.groupby("customer_id")["order_month"].min().rename("cohort_month")
    df = df.merge(first, on="customer_id", how="left")

    # Month index since cohort start
    df["month_index"] = (df["order_month"] - df["cohort_month"]).apply(lambda x: x.n)

    cohort = df.groupby(["cohort_month","month_index"])["customer_id"].nunique().reset_index(name="active_customers")
    cohort_pivot = cohort.pivot(index="cohort_month", columns="month_index", values="active_customers").fillna(0)

    # Retention %
    cohort_sizes = cohort_pivot[0].replace(0, 1)
    retention = cohort_pivot.div(cohort_sizes, axis=0).round(4)

    retention.to_csv(OUT / "cohort_retention_matrix.csv")
    print("✅ Wrote outputs/cohort_retention_matrix.csv")

if __name__ == "__main__":
    main()
