import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from src.recode import build, yes_no
from tests.make_fake import fake_brfss

def test_yes_no_codes():
    s = pd.Series([1, 2, 7, 9, np.nan])
    assert yes_no(s).tolist()[:2] == [1.0, 0.0] and yes_no(s)[2:].isna().all()

def test_no_survey_codes_survive():
    out = build(fake_brfss())
    flags = ["cost_barrier", "uninsured", "rural", "no_personal_doc", "fair_poor_health",
             "high_bp", "diabetes", "copd", "depression", "heart_disease"]
    for c in flags:
        assert set(out[c].dropna().unique()) <= {0.0, 1.0}, c
    assert "Uninsured" in set(out["insurance"])          # 88 kept as a real answer
    assert out["insurance"].isna().any()                  # 77/99 became missing

def test_reversed_blood_pressure():
    df = fake_brfss(n=3)
    df["_RFHYPE6"] = [1, 2, 9]
    assert build(df)["high_bp"].tolist()[:2] == [0.0, 1.0] and np.isnan(build(df)["high_bp"].iloc[2])