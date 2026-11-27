"""Statistical analysis: regression, correlations, distributions, and outliers."""
import numpy as np
import pandas as pd


def linear_regression_summary(df: pd.DataFrame, x_col: str, y_col: str) -> dict:
    """Compute OLS linear regression, Pearson correlation r, and R^2 safely."""
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return {"n": 0, "slope": 0.0, "intercept": 0.0, "r": 0.0, "r2": 0.0, "line": []}

    sub = df[[x_col, y_col]].dropna()
    n = len(sub)
    if n < 2 or sub[x_col].nunique() < 2 or sub[y_col].nunique() < 2:
        return {"n": n, "slope": 0.0, "intercept": 0.0, "r": 0.0, "r2": 0.0, "line": []}

    x = sub[x_col].to_numpy(dtype=float)
    y = sub[y_col].to_numpy(dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    if np.isnan(r):
        r = 0.0
    x_min, x_max = float(x.min()), float(x.max())

    return {
        "n": int(n),
        "slope": round(float(slope), 4),
        "intercept": round(float(intercept), 4),
        "r": round(r, 3),
        "r2": round(r * r, 3),
        "line": [
            [round(x_min, 3), round(float(slope * x_min + intercept), 3)],
            [round(x_max, 3), round(float(slope * x_max + intercept), 3)],
        ],
    }


def correlation_matrix(df: pd.DataFrame, cols: list[str]) -> dict:
    """Compute pairwise Pearson correlation matrix for numeric metrics."""
    valid_cols = [c for c in cols if c in df.columns]
    if df.empty or len(valid_cols) < 2:
        return {"columns": valid_cols, "matrix": []}

    sub = df[valid_cols].apply(pd.to_numeric, errors="coerce").dropna()
    if len(sub) < 3:
        return {"columns": valid_cols, "matrix": []}

    corr = sub.corr(method="pearson").fillna(0.0)
    matrix = []
    for i, c1 in enumerate(valid_cols):
        for j, c2 in enumerate(valid_cols):
            matrix.append([i, j, round(float(corr.loc[c1, c2]), 2)])
    return {"columns": valid_cols, "matrix": matrix, "n": int(len(sub))}


def histogram_bins(series: pd.Series, bins: int = 16) -> list[dict]:
    if series.empty:
        return []
    vals = pd.to_numeric(series, errors="coerce").dropna().to_numpy()
    if len(vals) == 0:
        return []
    counts, edges = np.histogram(vals, bins=bins)
    return [
        {
            "range": f"{edges[i]:.2f}–{edges[i + 1]:.2f}",
            "min": round(float(edges[i]), 2),
            "max": round(float(edges[i + 1]), 2),
            "count": int(counts[i]),
        }
        for i in range(len(counts))
    ]


def boxplot_stats_by_group(df: pd.DataFrame, group_col: str, value_col: str, order: list[str]) -> list[dict]:
    """Compute [min, Q1, median, Q3, max] summary per group."""
    if df.empty or group_col not in df.columns or value_col not in df.columns:
        return []
    results = []
    for grp in order:
        vals = pd.to_numeric(df[df[group_col] == grp][value_col], errors="coerce").dropna()
        if vals.empty:
            continue
        q = np.percentile(vals, [0, 25, 50, 75, 100])
        results.append({
            "group": grp,
            "count": int(len(vals)),
            "mean": round(float(vals.mean()), 2),
            "stats": [round(float(x), 2) for x in q],
        })
    return results


def detect_outliers(df: pd.DataFrame, metric_col: str, z_threshold: float = 1.8, limit: int = 12) -> list[dict]:
    """Detect statistical outliers (|z-score| >= z_threshold) with explicit sample size."""
    if df.empty or metric_col not in df.columns or len(df) < 5:
        return []
    vals = pd.to_numeric(df[metric_col], errors="coerce")
    std = float(vals.std(ddof=1))
    if std <= 0 or np.isnan(std):
        return []
    mean = float(vals.mean())
    d = df.copy()
    d["_z"] = (vals - mean) / std
    out = d[d["_z"].abs() >= z_threshold].sort_values("_z", key=lambda s: s.abs(), ascending=False).head(limit)
    return [
        {
            "player_id": int(r["player_id"]),
            "player_name": str(r["player_name"]),
            "team": str(r["team"]),
            "position": str(r["position"]),
            "minutes_played": int(r["minutes_played"]),
            "value": round(float(r[metric_col]), 2),
            "z_score": round(float(r["_z"]), 2),
            "direction": "High" if r["_z"] > 0 else "Low",
        }
        for _, r in out.iterrows()
    ]
