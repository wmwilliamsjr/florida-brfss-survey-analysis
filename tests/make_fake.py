import numpy as np, pandas as pd

def fake_brfss(n=6000, seed=1):
    r = np.random.default_rng(seed)
    df = pd.DataFrame({
        "_STATE": 12, "_STSTR": r.integers(121011, 121031, n), "_PSU": np.arange(n) + 2025000001,
        "_LLCPWT": r.gamma(2, 1500, n),
        "MEDCOST1": r.choice([1, 2, 7, 9, np.nan], n, p=[.14, .82, .02, .01, .01]),
        "PRIMINS2": r.choice([1, 2, 3, 4, 5, 7, 88, 77, 99], n),
        "_HLTHPL2": r.choice([1, 2, 9], n, p=[.85, .13, .02]),
        "_AGEG5YR": r.integers(1, 15, n), "_INCOMG1": r.choice([1, 2, 3, 4, 5, 6, 7, 9], n),
        "_RACEGR3": r.choice([1, 2, 3, 4, 5, 9], n), "_EDUCAG": r.choice([1, 2, 3, 4, 9], n),
        "SEXVAR": r.choice([1, 2], n), "_URBSTAT": r.choice([1, 2, np.nan], n, p=[.85, .14, .01]),
        "PERSDOC3": r.choice([1, 2, 3, 7, 9], n), "GENHLTH": r.choice([1, 2, 3, 4, 5, 7, 9], n),
        "_RFHYPE6": r.choice([1, 2, 9], n),
        "DIABETE4": r.choice([1, 2, 3, 4, 7, 9], n), "CHCCOPD3": r.choice([1, 2, 7, 9], n),
        "ADDEPEV3": r.choice([1, 2, 7, 9], n), "_MICHD": r.choice([1, 2, np.nan], n),
    })
    return df