"""Design-based survey estimates (Taylor linearization) for BRFSS-style data.

Stratified design, PSUs nested in strata, with-replacement approximation
(the same default as R's survey package and SAS PROC SURVEYFREQ).
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

Z = 1.959964


def _stratified_var(scores, strata, psu):
    """Variance of a total from per-record linearized scores."""
    d = pd.DataFrame({"u": scores, "h": strata, "j": psu})
    psu_tot = d.groupby(["h", "j"])["u"].sum().reset_index()
    var = 0.0
    for _, g in psu_tot.groupby("h"):
        n_h = len(g)
        if n_h < 2:          # lonely PSU: contributes 0 (R: "certainty")
            continue
        dev = g["u"] - g["u"].mean()
        var += n_h / (n_h - 1) * (dev ** 2).sum()
    return var


def weighted_prop(df, y, w="_LLCPWT", strata="_STSTR", psu="_PSU", domain=None):
    """Weighted proportion of y==1 with linearized SE.

    domain: optional boolean column. Rows outside the domain are KEPT
    (they count toward the design) but get zero weight in the estimate.
    Rows with y missing are treated as outside the domain.
    """
    d = df[[y, w, strata, psu] + ([domain] if domain else [])].copy()
    in_dom = d[y].notna()
    if domain:
        in_dom &= d[domain].fillna(False).astype(bool)
    wd = np.where(in_dom, d[w], 0.0)
    yv = d[y].fillna(0).to_numpy(float)
    N_d = wd.sum()
    p = (wd * yv).sum() / N_d
    scores = wd * (yv - p) / N_d
    se = np.sqrt(_stratified_var(scores, d[strata], d[psu]))
    n = int(in_dom.sum())
    # design effect: design variance / simple-random-sampling variance
    deff = se ** 2 / (p * (1 - p) / n) if 0 < p < 1 else np.nan
    return {"n": n, "pop_total": N_d, "pct": 100 * p, "se": 100 * se,
            "ci_low": 100 * max(0, p - Z * se), "ci_high": 100 * min(1, p + Z * se),
            "affected_pop": N_d * p, "deff": deff}


def by_group(df, y, group, **kw):
    """Domain estimates for each level of `group` (does NOT drop rows)."""
    rows = []
    for level in sorted(df[group].dropna().unique()):
        dom = f"__dom_{group}"
        tmp = df.assign(**{dom: df[group] == level})
        r = weighted_prop(tmp, y, domain=dom, **kw)
        r.update({"group": group, "level": level})
        rows.append(r)
    out = pd.DataFrame(rows)
    out["reliable"] = (out["n"] >= 50) & (out["se"] / out["pct"].clip(lower=1e-9) < 0.30)
    return out[["group", "level", "n", "pct", "se", "ci_low", "ci_high",
                "affected_pop", "deff", "reliable"]]


def svy_logit(df, y, X_cols, w="_LLCPWT", strata="_STSTR", psu="_PSU"):
    """Survey-weighted logistic regression with linearized (sandwich) SEs."""
    d = df[[y, w, strata, psu] + X_cols].dropna()
    X = sm.add_constant(pd.get_dummies(d[X_cols], drop_first=True).astype(float))
    yv = d[y].astype(float).to_numpy()
    wv = d[w].to_numpy(float)
    fit = sm.GLM(yv, X, family=sm.families.Binomial(), var_weights=wv).fit()
    p = np.asarray(fit.predict(X))
    Xa = X.to_numpy()
    A = (Xa * (wv * p * (1 - p))[:, None]).T @ Xa          # weighted information
    U = Xa * (wv * (yv - p))[:, None]                       # per-record scores
    B = np.zeros((Xa.shape[1],) * 2)
    U = pd.DataFrame(U).assign(h=d[strata].to_numpy(), j=d[psu].to_numpy())
    psu_tot = U.groupby(["h", "j"]).sum().reset_index()
    for _, g in psu_tot.groupby("h"):
        n_h = len(g)
        if n_h < 2:
            continue
        M = g.drop(columns=["h", "j"]).to_numpy()
        M = M - M.mean(axis=0)
        B += n_h / (n_h - 1) * M.T @ M
    Ainv = np.linalg.inv(A)
    V = Ainv @ B @ Ainv
    se = np.sqrt(np.diag(V))
    out = pd.DataFrame({"coef": fit.params.to_numpy(), "se": se}, index=X.columns)
    out["odds_ratio"] = np.exp(out["coef"])
    out["or_low"] = np.exp(out["coef"] - Z * out["se"])
    out["or_high"] = np.exp(out["coef"] + Z * out["se"])
    out["p_value"] = 2 * (1 - __import__("scipy").stats.norm.cdf(abs(out["coef"] / out["se"])))
    return out.round(4), int(len(d))