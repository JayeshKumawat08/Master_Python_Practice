import numpy as np
import pandas as pd

def retention() -> None:
    np.random.seed(42)

    customers = pd.DataFrame({
        "cust_id": np.arange(1,21),
        "segment": np.random.choice(["Enterprise","SMB","Startup"],size=20),
        "signup_date": pd.to_datetime("2025-01-01") + pd.to_timedelta(np.random.randint(0,120,size=20),unit="D"
        ),
    })
    no_orders = 200

    orders = pd.DataFrame({
        "order_id": np.arange(5001, 5001 + no_orders),
        "customer_id": np.random.randint(1, 21, size=no_orders),
        "order_date": pd.to_datetime("2026-01-01") + pd.to_timedelta(
            np.random.randint(0, 180, size=no_orders), unit="D"
        ),
        "amount": np.random.uniform(50, 1500, size=no_orders).round(2),
    })

    df = pd.merge(
        orders,
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    df = df.sort_values(by=["customer_id", "order_date"]).reset_index(drop=True)

    df["days_since_prev_order"] = (
        df.groupby("customer_id")["order_date"].diff().dt.days
    )

    df["cumulative_ltv"] = df.groupby("customer_id")["amount"].cumsum()

    df["rolling_3_order_avg"] = (
        df.groupby("customer_id")["amount"]
        .transform(lambda s: s.rolling(window=3, min_periods=1).mean())
        .round(2)
    )

    segment_report = (
        df.groupby("segment", as_index=False)
        .agg(
            unique_customers=("customer_id", "nunique"),
            total_orders=("order_id", "count"),
            total_revenue=("amount", "sum"),
            avg_days_between_orders=("days_since_prev_order", "mean"),
        )
        .round(2)
    )

    print("Sample Time-Series Features (Customer 1)")
    c1_cols = [
        "customer_id",
        "order_date",
        "amount",
        "days_since_prev_order",
        "cumulative_ltv",
        "rolling_3_order_avg",
    ]
    print(df.loc[df["customer_id"] == 1, c1_cols].head(6))

    print("\nSegment Retention Report")
    print(segment_report)


if __name__ == "__main__":
    retention()