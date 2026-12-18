import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from src.survey import weighted_prop, by_group, svy_logit
from src.recode import build
from tests.make_fake import fake_brfss

def test_equal_weights_matches_simple_mean():
    df = pd.DataFrame({"y": [1, 0, 0, 1, 0, 0, 0, 1], "_LLCPWT": 1.0,
                       "_STSTR": 1, "_PSU": range(8)})
    r = weighted_prop(df, "y")
    assert abs(r["pct"] - 37.5) < 1e-9
    # one stratum, each record its own PSU: var = n/(n-1) * sum((y-p)^2)/n^2
    p = .375; expected = np.sqrt(8 / 7 * ((df.y - p) ** 2).sum() / 64)
    assert abs(r["se"] / 100 - expected) < 1e-12

def test_weights_change_estimate():
    df = pd.DataFrame({"y": [1, 0], "_LLCPWT": [3.0, 1.0], "_STSTR": 1, "_PSU": [1, 2]})
    assert abs(weighted_prop(df, "y")["pct"] - 75) < 1e-9

def test_domain_keeps_rows_and_matches_subset_point_estimate():
    a = build(fake_brfss())
    dom = a.assign(d=a["sex"] == "Female")
    r_dom = weighted_prop(dom, "cost_barrier", domain="d")
    r_sub = weighted_prop(a[a.sex == "Female"], "cost_barrier")
    assert abs(r_dom["pct"] - r_sub["pct"]) < 1e-9

def test_by_group_and_logit_run():
    a = build(fake_brfss())
    t = by_group(a, "cost_barrier", "insurance")
    assert set(t.level) >= {"Uninsured", "Medicare"}
    res, n = svy_logit(a, "cost_barrier", ["insurance", "age_group", "sex"])
    assert n > 1000 and (res["se"] > 0).all()