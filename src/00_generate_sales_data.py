from __future__ import annotations
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

def main(seed: int = 7, n_orders: int = 120000) -> None:
    rng = np.random.default_rng(seed)

    start = datetime(2024, 1, 1)
    days = 365

    customer_ids = rng.integers(1, 25000, size=n_orders)
    order_dates = [ (start + timedelta(days=int(rng.integers(0, days)))).date().isoformat()
                    for _ in range(n_orders) ]
    regions = rng.choice(["Northeast","South","Midwest","West"], p=[0.28,0.25,0.22,0.25], size=n_orders)
    channels = rng.choice(["Web","Mobile","InStore"], p=[0.5,0.35,0.15], size=n_orders)
    product_cat = rng.choice(["Card","Loan","Savings","Other"], p=[0.35,0.25,0.25,0.15], size=n_orders)

    # Amount distribution by channel/category
    base = rng.normal(90, 40, size=n_orders).clip(5, 500)
    base *= np.where(channels=="Mobile", 1.05, 1.0)
    base *= np.where(product_cat=="Loan", 1.25, 1.0)
    base *= np.where(product_cat=="Savings", 0.85, 1.0)

    df = pd.DataFrame({
        "order_id": np.arange(1, n_orders+1),
        "customer_id": customer_ids,
        "order_date": order_dates,
        "region": regions,
        "channel": channels,
        "product_category": product_cat,
        "amount": np.round(base, 2)
    })

    df.to_csv(RAW / "sales.csv", index=False)
    print("✅ Generated data/raw/sales.csv")

if __name__ == "__main__":
    main()
