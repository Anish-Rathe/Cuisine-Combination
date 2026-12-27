from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "Dataset.csv"


def canonicalize_cuisines(raw: str) -> str:
    # Deduplicate and sort so "Chinese, North Indian" == "North Indian, Chinese"
    items = sorted({part.strip() for part in raw.split(",") if part.strip()})
    return ", ".join(items)


def main() -> None:
    df = pd.read_csv(DATASET_PATH, encoding="utf-8-sig")
    df = df.dropna(subset=["Cuisines", "Aggregate rating"]).copy()

    raw_unique = df["Cuisines"].str.strip().nunique()
    df["Cuisine Combo"] = df["Cuisines"].apply(canonicalize_cuisines)
    canon_unique = df["Cuisine Combo"].nunique()
    print(f"Unique cuisine combinations: {raw_unique:,} raw -> {canon_unique:,} canonical (sorted/deduplicated)")

    rated_df = df[df["Aggregate rating"] > 0]
    combo_all = (
        df.groupby("Cuisine Combo")["Aggregate rating"]
        .agg(
            **{
                "Count": "count",
                "Unrated Count": lambda s: int((s == 0).sum()),
                "Avg Rating (All)": "mean",
            }
        )
    )
    combo_rated = rated_df.groupby("Cuisine Combo")["Aggregate rating"].agg(
        **{
            "Rated Count": "count",
            "Avg Rating (Rated Only)": "mean",
        }
    )

    combo_stats = (
        combo_all.join(combo_rated, how="left")
        .fillna({"Rated Count": 0})
        .sort_values(by="Count", ascending=False)
        .reset_index()
    )
    combo_stats["Rated Count"] = combo_stats["Rated Count"].astype(int)
    combo_stats["Percentage"] = (combo_stats["Count"] / len(df)) * 100
    combo_stats = combo_stats[
        [
            "Cuisine Combo",
            "Count",
            "Percentage",
            "Unrated Count",
            "Avg Rating (All)",
            "Rated Count",
            "Avg Rating (Rated Only)",
        ]
    ]

    top_common = combo_stats.head(20)
    top_common.to_csv(BASE_DIR / "top_cuisine_combinations.csv", index=False, encoding="utf-8")

    # Filter to >= 10 rated restaurants to avoid tiny-sample distortion
    top_rated = (
        combo_stats[combo_stats["Rated Count"] >= 10]
        .sort_values(by="Avg Rating (Rated Only)", ascending=False)
        .head(20)
    )
    top_rated.to_csv(BASE_DIR / "top_rated_cuisine_combinations.csv", index=False, encoding="utf-8")

    print("\nTop 10 Most Common Cuisine Combinations:")
    print(top_common.head(10).to_string(index=False))
    print("\nTop 10 Highest-Rated Cuisine Combinations (min 10 rated restaurants):")
    print(top_rated.head(10).to_string(index=False))

    # Plot 1: Top 10 most common cuisine combinations
    p1 = top_common.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(p1["Cuisine Combo"], p1["Count"], color="cornflowerblue", edgecolor="navy", linewidth=0.4)
    ax.set_title("Top 10 Most Common Cuisine Combinations")
    ax.set_xlabel("Number of Restaurants")
    ax.set_ylabel("Cuisine Combination")
    ax.set_xlim(0, p1["Count"].max() * 1.24)
    ax.grid(axis="x", linestyle="--", alpha=0.6)
    for bar, cnt, avg_r in zip(bars, p1["Count"], p1["Avg Rating (Rated Only)"]):
        ax.text(
            bar.get_width() + p1["Count"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{cnt:,}  (rated avg {avg_r:.2f})",
            va="center",
            fontsize=8.5,
        )
    fig.tight_layout()
    fig.savefig(BASE_DIR / "top_10_cuisine_combinations.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Plot 2: Top 10 highest-rated cuisine combinations (n >= 10 rated)
    p2 = top_rated.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = [f"{c} (n={n})" for c, n in zip(p2["Cuisine Combo"], p2["Rated Count"])]
    bars = ax.barh(labels, p2["Avg Rating (Rated Only)"], color="mediumseagreen", edgecolor="darkgreen", linewidth=0.4)
    ax.set_title("Top 10 Highest-Rated Cuisine Combinations\n(Rated Only > 0, Min 10 Restaurants)")
    ax.set_xlabel("Average Rating")
    ax.set_ylabel("Cuisine Combination")
    ax.set_xlim(0, 5.0)
    ax.grid(axis="x", linestyle="--", alpha=0.6)
    for bar, val in zip(bars, p2["Avg Rating (Rated Only)"]):
        ax.text(val + 0.05, bar.get_y() + bar.get_height() / 2, f"{val:.2f}", va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(BASE_DIR / "top_10_rated_cuisine_combinations.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
