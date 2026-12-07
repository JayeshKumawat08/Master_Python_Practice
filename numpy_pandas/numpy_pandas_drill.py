import numpy as np
import pandas as pd

def run_analytics() -> None:
    np.random.seed(42)
    rows = 1000

    categories = np.random.choice(["Electronnics","Appreal","Home","Fitness"],size=rows)
    regions = np.random.choice(["North", "South", "East", "West"], size=rows)

    base_prices = np.random.uniform(20, 500, size=rows).round(2)
    quantities = np.random.randint(1, 10, size=rows)

    # 5 percent nan values
    nan_mask = np.random.rand(rows) < 0.05
    base_prices[nan_mask] = np.nan

    base_prices[[10, 250, 777]] = 99999.0

    df = pd.DataFrame({
        "order_id": np.arange(1001, 1001 + rows),
        "category": categories,
        "region": regions,
        "unit_price": base_prices,
        "quantity": quantities
    })

    print(f"Raw Shape: {df.shape} | Missing Prices: {df['unit_price'].isna().sum()}")

    mean_price = np.nanmean(df["unit_price"])
    std_price = np.nanstd(df["unit_price"])

    z_score = (df["unit_price"] - mean_price) / std_price
    df.loc[z_score.abs()>3,"unit_price"] = np.nan

    cat_median = df.groupby("category")["unit_price"].transform("median")
    df["unit_price"] = df["unit_price"].fillna(cat_median)

    df["total_revenue"] = df["unit_price"] * df["quantity"]


    conditions = [
        df["total_revenue"] >= 2000,
        df["total_revenue"] >= 800
    ]
    choices = ["VIP", "Standard"]
    df["order_tier"] = np.select(conditions, choices, default="Low")

    
    df["region_avg_rev"] = df.groupby("region")["total_revenue"].transform("mean")
    df["pct_vs_region_avg"] = ((df["total_revenue"] - df["region_avg_rev"]) / df["region_avg_rev"] * 100).round(2)

    summary = (
        df.groupby(["region", "category"], as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            gross_revenue=("total_revenue", "sum"),
            avg_order_value=("total_revenue", "mean"),
            vip_orders=("order_tier", lambda s: (s == "VIP").sum())
        )
        .sort_values(by="gross_revenue", ascending=False)
    )

    print("\n--- Cleaned Sample (Top 5 Rows) ---")
    print(df[["order_id", "category", "total_revenue", "order_tier", "pct_vs_region_avg"]].head())

    print("\n--- Top 5 Region-Category Revenue Drivers ---")
    print(summary.head())


if __name__ == "__main__":
    run_analytics()