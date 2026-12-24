from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "windsor_referenda_1927_1982.csv"
OUT_DIR = BASE_DIR / "outputs"
OUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)
df_full = df.dropna(subset=["yes_pct"]).copy()

cat_summary = df.groupby("category").agg(
    total_items=("topic", "count"),
    passed_count=("passed", "sum"),
    pass_rate_pct=("passed", lambda s: round(s.mean() * 100, 1)),
    mean_yes_pct=("yes_pct", lambda s: round(s.mean(), 2) if s.notna().any() else None),
).reset_index().sort_values("total_items", ascending=False)
cat_summary.to_csv(OUT_DIR / "referenda_by_category.csv", index=False)

print("=== Referenda Summary by Category (1927-1982) ===")
print(cat_summary.to_string(index=False))

sns.set_theme(style="whitegrid")
df_sorted = df_full.sort_values("yes_pct")
df_sorted["label"] = df_sorted["year"].astype(str) + " - " + df_sorted["topic"]

plt.figure(figsize=(10.5, 6.8))
colors = ["#2E86AB" if p >= 50 else "#C0392B" for p in df_sorted["yes_pct"]]
bars = plt.barh(df_sorted["label"], df_sorted["yes_pct"], color=colors, alpha=0.9)
plt.axvline(50, color="black", linestyle="--", linewidth=1.2, label="50% Threshold")

for bar, pct in zip(bars, df_sorted["yes_pct"]):
    plt.text(pct + 1.0, bar.get_y() + bar.get_height()/2, f"{pct:.1f}%", va="center", fontsize=8.5, fontweight="bold")

plt.title("City of Windsor Referenda & By-Laws: % Voting Yes / For (1928–1982)", fontsize=12, fontweight="bold")
plt.xlabel("Share Voting Yes / For (%)")
plt.xlim(0, 92)
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig(OUT_DIR / "referenda_yes_share.png", dpi=200)
plt.close()
print(f"\nSaved outputs to {OUT_DIR}")
