import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def run_reshaping_and_viz() -> None:
    np.random.seed(42)
    n_rows = 1500

    # =========================================================
    # 1. SIMULATE MARKETING CHANNEL & SPEND DATA
    # =========================================================
    channels = np.random.choice(["Organic", "Paid_Search", "Social", "Email"], size=n_rows)
    quarters = np.random.choice(["Q1", "Q2", "Q3", "Q4"], size=n_rows)

    # Give each channel a slightly different spending profile
    channel_multiplier = {
        "Organic": 1.0,
        "Paid_Search": 1.35,
        "Social": 0.85,
        "Email": 1.15,
    }
    base_spend = np.random.lognormal(mean=4.5, sigma=0.6, size=n_rows)
    spend = np.array([
        base_spend[i] * channel_multiplier[channels[i]] for i in range(n_rows)
    ]).round(2)

    df = pd.DataFrame({
        "user_id": np.arange(1, n_rows + 1),
        "channel": channels,
        "quarter": quarters,
        "spend": spend,
    })

    # =========================================================
    # 2. BINNING CONTINUOUS DATA (pd.qcut vs pd.cut)
    # =========================================================
    # pd.qcut splits data into equal-sized buckets (quartiles: 25% of users in each tier)
    df["spend_tier"] = pd.qcut(
        df["spend"],
        q=4,
        labels=["Bronze", "Silver", "Gold", "Platinum"],
    )

    # =========================================================
    # 3. RESHAPING: LONG TO WIDE (pivot_table)
    # =========================================================
    # Build a 2D Matrix: Rows = Channels, Columns = Quarters, Values = Median Spend
    revenue_matrix = pd.pivot_table(
        df,
        index="channel",
        columns="quarter",
        values="spend",
        aggfunc="median",
        fill_value=0,
    )

    print("--- Median Spend Matrix (Wide Format) ---")
    print(revenue_matrix.round(2))

    # =========================================================
    # 4. RESHAPING: WIDE BACK TO LONG (melt)
    # =========================================================
    # Essential when you receive Excel-style wide reports and need to feed them to Seaborn/ML
    long_format = revenue_matrix.reset_index().melt(
        id_vars="channel",
        var_name="quarter",
        value_name="median_spend",
    )
    print("\n--- Unpivoted Back to Long Format (Top 5 Rows) ---")
    print(long_format.head())

    # =========================================================
    # 5. EXECUTIVE VISUALIZATION (Object-Oriented Matplotlib + Seaborn)
    # =========================================================
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(14, 5))

    # Panel 1: Heatmap of the Pivot Table
    sns.heatmap(
        revenue_matrix,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        linewidths=0.5,
        ax=axes[0],
    )
    axes[0].set_title("Median Spend by Channel & Quarter ($)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Quarter")
    axes[0].set_ylabel("Acquisition Channel")

    # Panel 2: Boxplot showing distribution & outliers (log-skewed spend)
    sns.boxplot(
        data=df,
        x="channel",
        y="spend",
        hue="channel",
        legend=False,
        showfliers=False,  # Hides extreme outliers so the core boxes are readable
        ax=axes[1],
    )
    axes[1].set_title("Spend Distribution by Channel (Outliers Hidden)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Acquisition Channel")
    axes[1].set_ylabel("Spend ($)")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    run_reshaping_and_viz()