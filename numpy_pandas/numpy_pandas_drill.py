import numpy as np
import pandas as pd

def run_analytics_pipeline() -> None:
    np.random.seed(42)
    n_rows = 1000

    # =========================================================
    # 1. NUMPY: Generate Realistic Messy Dataset
    # =========================================================
    categories = np.random.choice(["Electronics", "Apparel", "Home", "Fitness"], size=n_rows)
    regions = np.random.choice(["North", "South", "East", "West"], size=n_rows)
    
    # Generate base prices with category-specific scales
    base_prices = np.random.uniform(20, 500, size=n_rows).round(2)
    quantities = np.random.randint(1, 10, size=n_rows)

    # Inject 5% missing values (NaN) into prices to simulate real-world corruption
    nan_mask = np.random.rand(n_rows) < 0.05
    base_prices[nan_mask] = np.nan

    # Inject 3 extreme outliers (data entry bugs)
    base_prices[[10, 250, 777]] = 99999.0

    df = pd.DataFrame({
        "order_id": np.arange(1001, 1001 + n_rows),
        "category": categories,
        "region": regions,
        "unit_price": base_prices,
        "quantity": quantities
    })

    print(f"Raw Shape: {df.shape} | Missing Prices: {df['unit_price'].isna().sum()}")

    # =========================================================
    # 2. NUMPY + PANDAS: Outlier Capping (Vectorized Z-Score)
    # =========================================================
    # Ignore NaNs when computing mean and std using np.nanmean / np.nanstd
    mean_price = np.nanmean(df["unit_price"])
    std_price = np.nanstd(df["unit_price"])

    # Flag any price > 3 standard deviations away as an outlier and convert to NaN
    z_scores = (df["unit_price"] - mean_price) / std_price
    df.loc[z_scores.abs() > 3, "unit_price"] = np.nan

    # =========================================================
    # 3. PANDAS: Group-Wise Median Imputation (.transform)
    # =========================================================
    # Top 1% Move: Fill missing prices with their OWN category's median, not the global median
    category_medians = df.groupby("category")["unit_price"].transform("median")
    df["unit_price"] = df["unit_price"].fillna(category_medians)

    # =========================================================
    # 4. NUMPY: Vectorized Feature Engineering
    # =========================================================
    df["total_revenue"] = df["unit_price"] * df["quantity"]

    # Assign order priority tiers without slow loops
    conditions = [
        df["total_revenue"] >= 2000,
        df["total_revenue"] >= 800
    ]
    choices = ["VIP", "Standard"]
    df["order_tier"] = np.select(conditions, choices, default="Low")

    # =========================================================
    # 5. PANDAS: Windowing & Named Aggregations
    # =========================================================
    # Compare each order's revenue against its region's average revenue
    df["region_avg_rev"] = df.groupby("region")["total_revenue"].transform("mean")
    df["pct_vs_region_avg"] = ((df["total_revenue"] - df["region_avg_rev"]) / df["region_avg_rev"] * 100).round(2)

    # Executive Summary Table using Named Aggregations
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
    run_analytics_pipeline()