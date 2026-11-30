"""The analysis the notebook runs, kept importable so it can be checked.

Written as plain functions rather than notebook cells so the numbers can be
verified outside Jupyter before they are presented inside it.
"""
import numpy as np
import pandas as pd
from scipy import stats

ARM = ["condition", "thinking_cap"]


def load(path="analysis/protocol_agreement_calls.csv"):
    df = pd.read_csv(path)
    df["thinking_cap"] = df["thinking_cap"].fillna(0).astype(int)
    df["arm"] = df.apply(
        lambda r: r.condition if r.thinking_cap == 0
        else f"{r.condition} t{r.thinking_cap}", axis=1)
    df["transcript_mb"] = df.transcript_bytes / 1024 / 1024
    return df


def arm_summary(df):
    g = df.groupby("arm").score
    out = pd.DataFrame({
        "calls": g.size(), "mean": g.mean().round(2), "median": g.median(),
        "sd": g.std(ddof=1).round(2), "min": g.min(), "max": g.max(),
    })
    # Standard error on the arm mean treating the SEED as the unit, not the
    # call: the three calls on one transcript are not independent samples of
    # the arm, so pooling them as 12 would understate the uncertainty.
    seed_means = df.groupby(["arm", "seed"]).score.mean().reset_index()
    sm = seed_means.groupby("arm").score
    n = sm.size()
    se = sm.std(ddof=1) / np.sqrt(n)
    # t, not 1.96. With four seeds the normal critical value understates the
    # interval by about 60 per cent, which would make arms look separable that
    # are not.
    crit = pd.Series(stats.t.ppf(0.975, n - 1), index=n.index)
    out["seeds"] = n
    out["se_seedwise"] = se.round(2)
    out["t_crit"] = crit.round(2)
    out["ci95_lo"] = (sm.mean() - crit * se).round(2)
    out["ci95_hi"] = (sm.mean() + crit * se).round(2)
    return out.sort_values("mean", ascending=False)


def variance_decomposition(df):
    """Split score variance into arm, seed-within-arm, and trial-within-seed.

    This is the question the study turns on: if the trial level holds most of
    the variance then no arm ordering is readable, however the means fall.
    Computed as a nested sum of squares, which needs no model fit and no
    distributional assumption.
    """
    grand = df.score.mean()
    arm_mean = df.groupby("arm").score.transform("mean")
    seed_mean = df.groupby(["arm", "seed"]).score.transform("mean")
    ss_arm = ((arm_mean - grand) ** 2).sum()
    ss_seed = ((seed_mean - arm_mean) ** 2).sum()
    ss_trial = ((df.score - seed_mean) ** 2).sum()
    total = ss_arm + ss_seed + ss_trial
    return pd.DataFrame({
        "level": ["between arms", "between seeds, within arm",
                  "between trials, within seed"],
        "sum_sq": [round(ss_arm, 1), round(ss_seed, 1), round(ss_trial, 1)],
        "share": [round(100 * ss_arm / total, 1), round(100 * ss_seed / total, 1),
                  round(100 * ss_trial / total, 1)],
    })


def spread_table(df):
    """One row per run, with the judge's disagreement and the covariates."""
    g = df.groupby(["arm", "seed"])
    out = g.agg(trials=("score", "size"), median=("score", "median"),
                spread=("score", lambda s: s.max() - s.min()),
                mb=("transcript_mb", "first"),
                events=("transcript_events", "first"),
                mean_seconds=("seconds", "mean"),
                retries=("transport_retries", "sum"),
                dropped=("dropped_citations", "sum")).reset_index()
    return out[out.trials == 3]


def spread_correlations(runs):
    """Does anything observable predict the judge's self-disagreement?

    Spearman, because the samples are small and the relationships need not be
    linear. With 27 runs these are suggestive at best; the point is to rule
    obvious explanations in or out, not to estimate an effect.
    """
    rows = []
    for col in ["mb", "events", "median", "mean_seconds"]:
        r = runs.spread.corr(runs[col], method="spearman")
        rows.append({"covariate": col, "spearman_rho": round(r, 3), "n": len(runs)})
    return pd.DataFrame(rows)
