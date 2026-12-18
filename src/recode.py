"""Turn raw BRFSS codes into analysis variables. Codes from the 2025 codebook."""
import numpy as np
import pandas as pd

def yes_no(s, yes=(1,), no=(2,)):
    """1 = yes, 0 = no, NaN = don't know (7) / refused (9) / not asked (blank)."""
    return pd.Series(np.select([s.isin(yes), s.isin(no)], [1.0, 0.0], np.nan), index=s.index)

INSURANCE = {1: "Employer/union", 2: "Self-purchased", 3: "Medicare", 4: "Medicare",
             5: "Medicaid/state", 6: "Medicaid/state", 9: "Medicaid/state",
             7: "Military/IHS/other", 8: "Military/IHS/other", 10: "Military/IHS/other",
             88: "Uninsured"}
AGE = {1: "18-34", 2: "18-34", 3: "18-34", 4: "35-49", 5: "35-49", 6: "35-49",
       7: "50-64", 8: "50-64", 9: "50-64", 10: "65+", 11: "65+", 12: "65+", 13: "65+"}
INCOME = {1: "<$25k", 2: "<$25k", 3: "$25-50k", 4: "$25-50k", 5: "$50-100k",
          6: "$100k+", 7: "$100k+", 9: "Income missing"}
RACE = {1: "White NH", 2: "Black NH", 3: "Other NH", 4: "Multiracial NH", 5: "Hispanic"}
EDUC = {1: "< High school", 2: "High school", 3: "Some college", 4: "College grad"}

def build(df):
    out = pd.DataFrame(index=df.index)
    for c in ["_STSTR", "_PSU", "_LLCPWT"]:
        out[c] = df[c]
    out["cost_barrier"] = yes_no(df["MEDCOST1"])
    out["insurance"] = df["PRIMINS2"].map(INSURANCE)          # 77/99/blank -> NaN; 88 = Uninsured
    out["uninsured"] = yes_no(df["_HLTHPL2"], yes=(2,), no=(1,))
    out["age_group"] = df["_AGEG5YR"].map(AGE)                # 14 -> NaN
    out["income"] = df["_INCOMG1"].map(INCOME)                # 9 -> "Income missing" (23% of FL)
    out["race_eth"] = df["_RACEGR3"].map(RACE)
    out["education"] = df["_EDUCAG"].map(EDUC)
    out["sex"] = df["SEXVAR"].map({1: "Male", 2: "Female"})
    out["rural"] = yes_no(df["_URBSTAT"], yes=(2,), no=(1,))
    out["no_personal_doc"] = yes_no(df["PERSDOC3"], yes=(3,), no=(1, 2))
    out["fair_poor_health"] = yes_no(df["GENHLTH"], yes=(4, 5), no=(1, 2, 3))
    out["high_bp"] = yes_no(df["_RFHYPE6"], yes=(2,), no=(1,))  # reversed: 2 = Yes
    out["diabetes"] = yes_no(df["DIABETE4"], yes=(1,), no=(2, 3, 4))
    out["copd"] = yes_no(df["CHCCOPD3"])
    out["depression"] = yes_no(df["ADDEPEV3"])
    out["heart_disease"] = yes_no(df["_MICHD"])
    conds = out[["diabetes", "copd", "depression", "heart_disease"]]
    out["n_chronic"] = conds.sum(axis=1, min_count=4)          # NaN if any unknown
    out["chronic_group"] = pd.cut(out["n_chronic"], [-1, 0, 1, 9], labels=["0", "1", "2+"]).astype(object)
    return out