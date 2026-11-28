"""Normalize collected project rows and compute robust descriptive metrics."""
from __future__ import annotations
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import kruskal, mannwhitneyu, spearmanr

def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["date_created", "date_modified", "dateReleased", "dateModified"]:
        if col in df: df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)
    return df

def load(path: Path) -> pd.DataFrame:
    rows = [json.loads(x) for x in (path / "projects.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return parse_dates(pd.json_normalize(rows))

def first(df: pd.DataFrame, *cols: str) -> pd.Series:
    out = pd.Series(np.nan, index=df.index, dtype="object")
    for c in cols:
        if c in df: out = out.fillna(df[c])
    return out

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--input", type=Path, default=Path("data/normalized")); ap.add_argument("--out", type=Path, default=Path("data/analysis")); args = ap.parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    df = load(args.input)
    df["project_id"] = first(df, "id", "project_id").astype("string")
    df["title"] = first(df, "title", "name").astype("string")
    df["downloads"] = pd.to_numeric(first(df, "downloads", "downloadCount"), errors="coerce")
    df["modified"] = pd.to_datetime(first(df, "date_modified", "dateModified"), errors="coerce", utc=True)
    now = pd.Timestamp.now(tz="UTC")
    df["age_days"] = (now - pd.to_datetime(first(df, "date_created", "dateCreated"), errors="coerce", utc=True)).dt.total_seconds() / 86400
    df["log_downloads"] = np.log1p(df["downloads"])
    df["downloads_per_age_year"] = df["downloads"] / (df["age_days"] / 365.25).clip(lower=1/365.25)
    df["stale_180d"] = df["modified"].notna() & ((now - df["modified"]).dt.days >= 180)
    df.to_csv(args.out / "project_metrics.csv", index=False)
    numeric = [c for c in ["downloads", "log_downloads", "age_days", "downloads_per_age_year"] if c in df]
    summary = df[numeric].describe(percentiles=[.25, .5, .75]).T if numeric else pd.DataFrame()
    summary.to_csv(args.out / "summary.csv")
    tests = []
    if "source" in df and df["source"].nunique() == 2:
        groups = [g["log_downloads"].dropna() for _, g in df.groupby("source")]
        if all(len(g) >= 2 for g in groups): tests.append({"test": "mann_whitney_u", "statistic": mannwhitneyu(*groups, alternative="two-sided").statistic, "pvalue": mannwhitneyu(*groups, alternative="two-sided").pvalue})
    if "downloads" in df and "age_days" in df: 
        x = df[["downloads", "age_days"]].dropna(); r = spearmanr(x["downloads"], x["age_days"]); tests.append({"test": "spearman_downloads_age", "statistic": r.statistic, "pvalue": r.pvalue, "n": len(x)})
    pd.DataFrame(tests).to_csv(args.out / "tests.csv", index=False)
    print(json.dumps({"rows": len(df), "output": str(args.out), "synthetic": False}, indent=2))

if __name__ == "__main__": main()
