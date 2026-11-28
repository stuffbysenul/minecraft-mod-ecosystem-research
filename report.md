# Empirical Analysis of Mod Popularity & Ecosystem Maintenance Across Minecraft Mod Loaders and Game Versions

**Study status:** preregistered-style protocol and executable analysis package. No live collection was performed while drafting this report; therefore, it contains no invented sample sizes, effect sizes, p-values, or benchmark values.

## Title, Abstract & Executive Summary

### Abstract

This study specifies a reproducible, longitudinal comparison of Minecraft mod popularity, release-version fragmentation, and maintenance across Forge, Fabric, NeoForge, and Quilt. It combines public project metadata from Modrinth API v2, CurseForge REST API v1, and GitHub REST/GraphQL APIs, with project-level deduplication and explicit treatment of missing, private, deleted, or mirrored repositories. The principal outcomes are download velocity, version adoption lag, maintenance velocity, staleness/abandonment indicators, dependency fan-out/fan-in, and cross-platform publishing. The analysis uses robust descriptive statistics, Mann–Whitney U and Kruskal–Wallis tests, Spearman correlations, regression with age/exposure controls, and survival-style time-to-staleness framing. Scripts in `scripts/` implement collection, normalization, analysis, and publication-ready figures. Results must be generated from a timestamped API snapshot and reported with collection dates, API response metadata, missingness, and sensitivity analyses.

## Executive Summary

The unit of analysis is a canonical mod project, optionally observed at project–loader–game-version and project–day levels. Modrinth and CurseForge records are linked using stable IDs where available and conservative name/author/repository evidence otherwise; ambiguous matches are retained as unresolved rather than forced. GitHub data are joined only when a repository URL is explicit or the match is independently corroborated. Popularity is measured as both cumulative downloads and age-normalized recent velocity. Maintenance is not inferred from downloads alone: it is operationalized using release recency, commits, issue activity, dependency structure, and continued distribution updates.

The package is designed to answer the RQs after a live run. Until then, statements below are hypotheses and methodological expectations, not empirical findings.

## 1. Research Questions & Hypotheses

### RQ1 — Loader and version fragmentation

How do download distributions, version adoption lag, and multi-loader/multi-version support correlate with total and recent download velocity?

* **H1a:** Greater supported-version breadth is positively associated with cumulative downloads, but the association attenuates after controlling for project age and category.
* **H1b:** Lower version adoption lag is associated with higher recent download velocity, with the association potentially differing by loader and release line.
* **H1c:** Multi-loader publication is associated with higher visibility and recent velocity, while also exhibiting greater release-surface complexity.

### RQ2 — Maintenance longevity and abandonment

What repository and distribution signals distinguish actively maintained, stale, and abandoned mods?

* **H2a:** More recent releases, higher recent commit frequency, and nonzero issue-response activity are associated with lower staleness risk.
* **H2b:** A large open-issue backlog alone is not a reliable abandonment signal; backlog normalized by project age and recent issue closure is more informative.
* **H2c:** Deep or highly connected dependency relationships are associated with greater maintenance burden, conditional on project size and loader breadth.

### RQ3 — Cross-platform and dependency dynamics

How do library/API dependencies and dual-platform publishing relate to visibility, update speed, and maintenance burden?

* **H3a:** Publishing on both Modrinth and CurseForge is associated with higher observed visibility, partly mediated by project age and audience reach.
* **H3b:** Explicit GitHub linkage is associated with higher observed maintenance transparency, but not necessarily lower maintenance burden.
* **H3c:** Dependency fan-out and fan-in predict update lag and co-staleness, especially around major game-version transitions.

These are directional hypotheses, not causal claims.

## 2. Dataset Design and API Collection Methodology

### Scope and inclusion criteria

Include projects that satisfy all of the following at collection time: (1) are categorized as Minecraft mods on at least one target platform; (2) expose a stable platform identifier; (3) have at least one release/file/version record intersecting the target game-version set `{1.16.5, 1.18.2, 1.19.2, 1.20.1, 1.21.x, 26.x}` or are returned by a documented loader/version discovery query; and (4) have sufficient metadata to identify a project name and platform. Loaders are restricted to Forge, Fabric, NeoForge, and Quilt. `1.21.x` is represented as the exact minor versions returned by the APIs, not as an invented aggregate; `26.x` is likewise expanded from observed API values.

Exclude resource packs, shaders, modpacks, worlds, plugins, libraries with no distributable mod artifact, deleted/unavailable records, records whose only evidence is an unverified name collision, and files that cannot be tied to a project. Do not silently exclude projects because they lack GitHub, CurseForge, or Modrinth; represent those as missing platform/repository observations.

### Modrinth API v2

Use `https://api.modrinth.com/v2`. Search and project/version endpoints are paginated; the collector requests bounded pages, records query parameters, response timestamps, status codes, and pagination state, and caches each successful response under `data/raw/modrinth/`. Every request sends a descriptive `User-Agent` containing project name, contact URL or email, and version. The collector honors `Retry-After`, uses exponential backoff with jitter for 429/5xx/timeouts, and stops after a configurable retry budget. It does not parallelize aggressively. For large result sets, use the API’s documented limit/offset parameters and persist checkpoints so interrupted runs resume safely.

### CurseForge REST API v1

Use `https://api.curseforge.com/v1` with `CURSEFORGE_API_KEY` supplied through the environment; never commit the key. Query filters should constrain game ID, class/category (mods), game versions, and page size/offset. The collector records the endpoint, filter, pagination, and a redacted request manifest. If the key is absent or the endpoint is unavailable, collection continues for other sources and reports the missing source explicitly. CurseForge download totals are treated as platform-reported counts and are not assumed comparable in scale to Modrinth without normalization.

### GitHub REST/GraphQL APIs

Use repository metadata, releases, commits, issues, labels, and dependency manifests where available. REST is sufficient for the baseline; GraphQL may be used for batched issue/commit queries with a token. Respect primary and secondary rate limits, `X-RateLimit-Reset`, pagination, conditional requests, and repository visibility. Do not infer that an unlinked similarly named repository belongs to a mod. For GitHub-hosted projects, record public repository URL, default branch, archived flag, created/pushed timestamps, releases, issue counts, and recent event windows. Dependabot or code scanning issues are not treated as mod issue backlog unless the query explicitly scopes them.

### Deduplication and provenance

Canonical keys are platform ID first; cross-platform links use explicit URLs, normalized repository URLs, and conservative metadata matching. Maintain a `link_confidence` field (`explicit`, `strong`, `weak`, `unresolved`) and retain source-specific IDs. A project’s total downloads are not summed across platforms as if they were the same exposure; report platform-specific and combined-with-caveat measures. Raw responses are immutable cache inputs; normalized tables include `source`, `retrieved_at_utc`, `raw_path`, and schema version.

## 3. Metric Definitions and Operationalization

* **Cumulative popularity:** source-reported total downloads, retained separately by platform.
* **Recent download velocity:** downloads over the most recent observed interval divided by interval length. If a platform provides no time series, use release/file download observations only as an explicitly labeled proxy; never fabricate a daily series.
* **Project age:** days from first observed release/project creation to snapshot date. Report both calendar age and observation-window age.
* **Supported-version breadth:** number of distinct target game versions with at least one compatible distributable file, plus entropy over supported versions as a fragmentation measure.
* **Loader breadth:** count of distinct target loaders with compatible files.
* **Version adoption lag:** days between upstream game-version release date (from a version calendar captured in `data/`) and the project’s first compatible release. If the upstream date is unavailable, lag is missing, not zero.
* **Maintenance velocity:** releases per 90 days, commits per 90 days, and median inter-release interval; compute only when timestamps and denominators are available.
* **Staleness:** primary threshold: no compatible release and no repository push in 180 days; sensitivity thresholds: 90 and 365 days. Label this “stale under rule X,” not abandoned.
* **Abandonment:** stronger composite label requiring staleness plus archived repository or no releases/commits over 365 days, with sensitivity analysis for projects without GitHub.
* **Issue burden:** open issues, open issues per project-age year, and closure-to-opening ratio in the recent window. Missing issue tracking is distinct from zero.
* **Dependency fan-out:** number of direct declared dependencies of a project. **Fan-in:** number of sampled projects depending on it. Dependency manifests are source-specific and incomplete.
* **Cross-platform breadth:** indicators for Modrinth, CurseForge, and explicit GitHub publication/linkage.
* **Popularity normalization:** `log1p(downloads)`, downloads per project-age year, and recent velocity per supported loader/version cell. All models include age and source controls where possible.

Thresholds are operational conventions and must be preregistered before inspecting outcome distributions.

## 4. Statistical and Analytical Plan

1. Validate schema, duplicate keys, timestamp ranges, missingness, and cross-source link confidence. Produce a data-quality table before hypothesis tests.
2. Describe distributions by loader, game version, source, and project cohort using median, IQR, MAD, and bootstrap confidence intervals. Use log axes for heavy-tailed downloads.
3. Use Mann–Whitney U for two-group comparisons and Kruskal–Wallis for three or more groups, followed by Holm-adjusted pairwise tests and rank-biserial or epsilon-squared effect sizes. Report exact n and missingness.
4. Use Spearman rank correlations for breadth, lag, velocity, and maintenance metrics; report confidence intervals via bootstrap and avoid treating correlation as causation.
5. Fit transparent regression models: `log1p(recent_velocity)` or `log1p(downloads_per_age_year)` as outcomes; predictors include loader breadth, version breadth, adoption lag, cross-platform indicators, dependency fan-out, age, source, and category. Use robust standard errors, predeclared transformations, collinearity diagnostics, and sensitivity to excluding extreme projects.
6. Frame survival analysis as time to staleness/abandonment, with right censoring at snapshot date. Use Kaplan–Meier curves by loader breadth/cross-platform status and Cox models only if proportional-hazards diagnostics are acceptable; otherwise report restricted mean survival time or discrete-time hazards.
7. Correct for multiple testing within hypothesis families. Treat p-values as secondary to effect sizes, uncertainty, and practical magnitude.

### Visualization specification

The chart script emits: (a) violin/box plots of log-normalized popularity by loader; (b) empirical CDFs of version lag; (c) loader × game-version heatmaps of project counts and median velocity; (d) log-log scatterplots of age, breadth, and velocity with rank correlation; (e) release/commit trend plots; (f) dependency fan-out/fan-in distributions; and (g) Kaplan–Meier curves where event/censoring data are available. Each figure includes units, sample size, source/snapshot date, and a machine-readable companion table.

## 5. Expected Findings, Interpretation, and Engineering Recommendations

Expected patterns are hypotheses: downloads will likely be highly skewed; established projects may support more versions; multi-loader publication may increase reach while increasing release coordination; and missing GitHub links may make maintenance appear less transparent than it is. These expectations are not results.

For authors: publish explicit repository links, machine-readable dependency metadata, changelogs, and timely compatibility releases; avoid leaving stale files discoverable without status notes. For modpack curators: prioritize recent compatibility evidence, repository activity, issue-response signals, and dependency health over cumulative downloads alone. For tool builders: preserve source provenance, surface version lag and staleness with uncertainty, distinguish missing from zero, and provide loader/version-aware recommendations.

## 6. Threats to Validity

* **Internal validity:** API snapshots differ in timing, schemas, pagination, and counting rules; retries and rate limits can create differential missingness. Cross-platform linkage may misclassify projects. Cumulative downloads may include modpacks, mirrors, automated clients, or platform-specific inflation.
* **External validity:** Public metadata overrepresents visible, successful, and indexed projects; private, deleted, region-restricted, or self-hosted repositories are underobserved. Results generalize to the sampled public ecosystem, not all Minecraft modding.
* **Construct validity:** “Maintenance” is multidimensional; commits can be generated by bots, release recency can reflect a dormant but complete project, and open issues can reflect popularity rather than neglect. “Popularity” is platform-specific exposure, not quality or user satisfaction.
* **Conclusion validity:** Heavy tails, dependence among versions/files, missing-not-at-random GitHub links, multiple comparisons, and confounding by project age/category can distort inference. Use robust tests, clustered/bootstrap uncertainty, sensitivity analyses, and cautious language.

## 7. Reproducibility and Repository Layout

```text
Research/
├── data/
│   ├── raw/             # immutable API JSON, manifests, rate-limit metadata
│   └── normalized/      # CSV/Parquet tables produced by collection
├── figures/             # PNG/PDF figures and CSV summaries
├── scripts/
│   ├── collect_data.py
│   ├── analyze_metrics.py
│   └── make_charts.py
├── report.md
└── requirements.txt
```

Setup:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:CURSEFORGE_API_KEY = "..." # optional; do not commit
python scripts/collect_data.py --out data --user-agent "MinecraftModStudy/0.1 (contact: research@example.org)"
python scripts/analyze_metrics.py --input data/normalized --out data/analysis
python scripts/make_charts.py --input data/analysis --out figures
```

The collector’s default is conservative and may require multiple runs. Every run writes a manifest containing UTC time, script version, endpoint, query, response status, retry count, and file hash. For publication, archive the manifest and raw responses permitted by each API’s terms, record exact package versions, and pin the upstream version calendar. Synthetic fixtures, if used for CI, must be labeled `synthetic=true` and never mixed with live results.

## 8. Results Reporting Template

After collection, replace this section with generated tables and figures. Report: snapshot interval; included/excluded counts by reason; platform/link confidence; missingness by variable; median/IQR outcomes; effect sizes and confidence intervals; adjusted p-values; model coefficients with diagnostics; sensitivity thresholds; and a statement of which hypotheses were supported, unsupported, or indeterminate. If an API source was unavailable, report the outage and do not impute platform observations as zeros.

## References and API Documentation

Use the retrieved documentation versions in the run manifest, including Modrinth API v2 documentation, CurseForge for Authors/API documentation, GitHub REST API documentation, GitHub GraphQL API documentation, and the statistical method references for Mann–Whitney U, Kruskal–Wallis, Spearman correlation, survival analysis, and bootstrap confidence intervals. The scripts intentionally do not hard-code undocumented endpoint behavior.
