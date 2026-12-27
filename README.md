# Cuisine Combination

Identifies the most common and highest-rated multi-cuisine combinations across 9,542 listings. Cuisine tags are deduplicated and sorted canonically per row, collapsing 1,825 raw strings to **1,339 unique combinations**.

## Key Findings

- **Most common:** `North Indian` (936), `Chinese, North Indian` (616), `Mughlai, North Indian` (395).
- **Highest-rated (rated only, `n >= 10`):** `Modern Indian` (4.35, `n = 11`), `Indian` (4.25, `n = 18`), `Seafood` (4.11, `n = 14`).

## Files

- `task2.py` — Analysis and visualization script.
- `Dataset.csv` — Restaurant dataset (9,551 rows × 21 columns).
- `top_cuisine_combinations.csv` — Top 20 most frequent combinations.
- `top_rated_cuisine_combinations.csv` — Top 20 highest-rated combinations (`n >= 10` rated).
- `top_10_cuisine_combinations.png` — Bar chart of top 10 most common combinations.
- `top_10_rated_cuisine_combinations.png` — Bar chart of top 10 highest-rated combinations.

## Usage

```bash
pip install -r requirements.txt
python task2.py
```

![Top 10 Cuisine Combinations](top_10_cuisine_combinations.png)
![Top 10 Rated Cuisine Combinations](top_10_rated_cuisine_combinations.png)
