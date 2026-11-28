"""Create publication-ready exploratory charts from normalized analysis output."""
from __future__ import annotations
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--input", type=Path, default=Path("data/analysis")); ap.add_argument("--out", type=Path, default=Path("figures")); args = ap.parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.input / "project_metrics.csv")
    sns.set_theme(style="whitegrid", context="paper")
    if "source" in df and "log_downloads" in df:
        plt.figure(figsize=(7, 4)); sns.boxplot(data=df, x="source", y="log_downloads", showfliers=False); sns.stripplot(data=df, x="source", y="log_downloads", color="black", alpha=.25, size=2); plt.ylabel("log(1 + reported downloads)"); plt.xlabel("Platform"); plt.tight_layout(); plt.savefig(args.out / "popularity_by_platform.png", dpi=300); plt.close()
    if "age_days" in df and "downloads_per_age_year" in df:
        plt.figure(figsize=(6, 4)); sns.scatterplot(data=df, x="age_days", y="downloads_per_age_year", hue="source" if "source" in df else None, alpha=.6); plt.yscale("log"); plt.xlabel("Project age (days)"); plt.ylabel("Downloads per project-age year"); plt.tight_layout(); plt.savefig(args.out / "age_vs_normalized_popularity.png", dpi=300); plt.close()
    if "modified" in df:
        df["modified"] = pd.to_datetime(df["modified"], errors="coerce", utc=True); df["days_since_modified"] = (pd.Timestamp.now(tz="UTC") - df["modified"]).dt.days
        plt.figure(figsize=(6, 4)); sns.ecdfplot(data=df.dropna(subset=["days_since_modified"]), x="days_since_modified", hue="source" if "source" in df else None); plt.xlabel("Days since last observed modification"); plt.ylabel("Empirical CDF"); plt.tight_layout(); plt.savefig(args.out / "staleness_ecdf.png", dpi=300); plt.close()

if __name__ == "__main__": main()
