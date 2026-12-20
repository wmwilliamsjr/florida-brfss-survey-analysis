"""Clean CMS HCAHPS-Hospital.csv (long format) into one row per Florida hospital."""
import pandas as pd

def load_hcahps(path, state="FL"):
    df = pd.read_csv(path, dtype={"Facility ID": str, "ZIP Code": str})  # keep leading zeros
    df = df[df["State"] == state].copy()
    for c in ["Patient Survey Star Rating", "HCAHPS Answer Percent",
              "HCAHPS Linear Mean Value", "Number of Completed Surveys",
              "Survey Response Rate Percent"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")   # "Not Available"/"Not Applicable" -> NaN
    return df

def measure_catalog(df):
    """Which measure IDs exist and what they ask. Read this before choosing measures."""
    return (df.groupby("HCAHPS Measure ID")
              .agg(question=("HCAHPS Question", "first"),
                   answer=("HCAHPS Answer Description", "first"),
                   has_pct=("HCAHPS Answer Percent", lambda s: s.notna().mean()),
                   has_star=("Patient Survey Star Rating", lambda s: s.notna().mean()))
              .reset_index())

def hospital_wide(df, pct_ids, star_ids=()):
    """One row per hospital: chosen answer percents + star ratings + survey counts."""
    base = (df.groupby("Facility ID")
              .agg(name=("Facility Name", "first"), city=("City/Town", "first"),
                   county=("County/Parish", "first"),
                   completed=("Number of Completed Surveys", "max"),
                   response_rate=("Survey Response Rate Percent", "max")))
    pct = (df[df["HCAHPS Measure ID"].isin(pct_ids)]
             .pivot_table(index="Facility ID", columns="HCAHPS Measure ID",
                          values="HCAHPS Answer Percent", aggfunc="first"))
    star = (df[df["HCAHPS Measure ID"].isin(star_ids)]
              .pivot_table(index="Facility ID", columns="HCAHPS Measure ID",
                           values="Patient Survey Star Rating", aggfunc="first"))
    out = base.join(pct).join(star)
    out["small_sample"] = out["completed"] < 100
    return out.reset_index()