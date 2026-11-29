# Empirical Analysis of Minecraft Mod Popularity & Ecosystem Maintenance

An empirical, reproducible study of Minecraft mod popularity, loader/version fragmentation, dependency networks, and long-term ecosystem maintenance across Forge, Fabric, NeoForge, and Quilt. The project combines Modrinth, CurseForge, and GitHub metadata into transparent metrics, statistical tests, and publication-ready visualizations.

> **Current status:** exploratory pipeline validated with a preliminary Modrinth-only sample of 150 projects. The current snapshot is not yet a complete cross-platform benchmark: CurseForge and GitHub enrichment are pending, and version-lag estimates require per-release history collection.

## Read the report online

You can read the full research report directly in GitHub without cloning or downloading this repository: **[Open the report](report.md)**. The report contains the research questions, API methodology, metric definitions, statistical analysis plan, expected findings, threats to validity, and reproducibility instructions.

## Research questions

1. How do loader/version fragmentation, adoption lag, and multi-loader support relate to download velocity?
2. Which repository and distribution signals distinguish active, stale, and abandoned projects?
3. How do dependencies and dual-platform publishing relate to visibility, update speed, and maintenance burden?

## Repository contents

```text
├── report.md                  # Full research protocol and reporting template
├── scripts/
│   ├── collect_data.py        # Modrinth/CurseForge collection with caching and retries
│   ├── analyze_metrics.py     # Normalization, metrics, summaries, tests
│   └── make_charts.py         # Publication-ready exploratory figures
├── data/
│   ├── raw/                   # Cached API responses; do not edit manually
│   ├── normalized/            # Normalized project records
│   └── analysis/              # Metrics, summaries, and statistical outputs
├── figures/                   # Generated charts
└── requirements.txt
```

## Preliminary result

For the current Modrinth-only exploratory sample (`n = 150`), cumulative downloads had a modest positive association with project age:

```text
Spearman ρ = 0.246
p = 0.00239
```

This is observational and does not establish causality. It should not be generalized to CurseForge, GitHub, or the full Minecraft mod ecosystem.

## Quick start

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts\collect_data.py `
  --out data `
  --user-agent "SenuMajitha-ModEcosystemResearch/1.0 (github.com/stuffbysenul)" `
  --max-projects 150

python scripts\analyze_metrics.py --input data\normalized --out data\analysis
python scripts\make_charts.py --input data\analysis --out figures
```

`CURSEFORGE_API_KEY` is optional for the current collector. If absent, CurseForge is skipped and the manifest records that fact. Never commit API keys.

## Reproducibility and interpretation

Every collection run writes a manifest with retrieval time, target loaders/versions, source counts, and whether the data are synthetic. Raw API responses and normalized data should be archived with the manifest for a published result. Missing values mean “not observed” and must not be silently converted to zero.

The complete methodology, inclusion/exclusion criteria, metric definitions, statistical plan, visualization specifications, and threats to validity are documented in [report.md](report.md).

## Roadmap

- Collect project version/file histories for exact loader and game-version support.
- Add explicit `1.21.x` and `26.x` version-calendar handling.
- Add CurseForge API collection with authenticated requests.
- Enrich explicit GitHub repositories with releases, commits, issues, and dependency manifests.
- Add conservative cross-platform deduplication and link-confidence scoring.
- Add survival-style time-to-staleness analysis and loader/version heatmaps.

## License and data use

Add a repository-specific software and data license before public release. Respect the terms, rate limits, attribution requirements, and redistribution policies of Modrinth, CurseForge, GitHub, and any linked services. This repository does not claim ownership of third-party API data.
