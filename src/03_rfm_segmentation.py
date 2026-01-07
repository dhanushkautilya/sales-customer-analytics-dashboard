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

    snapshot = df["order_date"].max() + pd.Timedelta(days=1)

    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda x: (snapshot - x.max()).days),
        frequency=("order_id","count"),
        monetary=("amount","sum")
    ).reset_index()

    # Score: lower recency is better; higher freq/monetary is better
    rfm["r_score"] = pd.qcut(rfm["recency"], 5, labels=[5,4,3,2,1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)

    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    def segment(row):
        if row["rfm_score"] >= 13:
            return "Champions"
        if row["rfm_score"] >= 10:
            return "Loyal"
        if row["rfm_score"] >= 8:
            return "Potential Loyalist"
        if row["r_score"] <= 2 and row["frequency"] <= 2:
            return "At Risk"
        return "Needs Attention"

    rfm["segment"] = rfm.apply(segment, axis=1)
    rfm.to_csv(OUT / "rfm_segments.csv", index=False)

    # Executive summary (simple)
    seg_counts = rfm["segment"].value_counts().to_frame("customers")
    summary = ["# Executive Summary\n",
               "## Segment Breakdown\n",
               seg_counts.to_markdown(),
               "\n\n## Recommended Actions\n",
               "- Champions: premium upsell + referrals\n",
               "- Loyal: retention perks + cross-sell\n",
               "- Potential Loyalist: onboarding + targeted offers\n",
               "- At Risk: win-back incentives + support outreach\n",
               "- Needs Attention: nurture campaigns + feature education\n"]
    (OUT / "executive_summary.md").write_text("\n".join(summary))

    print("✅ Wrote outputs/rfm_segments.csv and outputs/executive_summary.md")

if __name__ == "__main__":
    main()
