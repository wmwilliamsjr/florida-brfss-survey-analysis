"""Read the national BRFSS SAS transport file and keep Florida (_STATE == 12)."""
import sys
from pathlib import Path
import pandas as pd

KEEP = ["_STATE", "_STSTR", "_PSU", "_LLCPWT", "SEQNO", "IMONTH", "QSTVER",
        "MEDCOST1", "PRIMINS2", "_HLTHPL2", "PERSDOC3", "CHECKUP1", "GENHLTH",
        "DIABETE4", "CHCCOPD3", "ADDEPEV3", "_MICHD", "_RFHYPE6",
        "_AGEG5YR", "_INCOMG1", "_RACEGR3", "_EDUCAG", "SEXVAR", "_URBSTAT",
        "SDHBILLS", "SDHFOOD1", "SDHTRNSP", "FOODSTMP"]

def load_florida(xpt_path, out_path="data/brfss2025_fl.parquet", chunksize=50_000):
    parts = []
    reader = pd.read_sas(xpt_path, format="xport", chunksize=chunksize)
    for chunk in reader:
        chunk.columns = [c.strip().upper() for c in chunk.columns]
        fl = chunk.loc[chunk["_STATE"] == 12, [c for c in KEEP if c in chunk.columns]]
        parts.append(fl)
    df = pd.concat(parts, ignore_index=True)
    # SAS-transport quirk: true zeros can come back as 5.397605e-79
    num = df.select_dtypes("number").columns
    df[num] = df[num].mask(df[num].abs() < 1e-70, 0)
    missing = sorted(set(KEEP) - set(df.columns))
    if missing:
        print("Not in file (check the codebook):", missing)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out_path, index=False)
    print(f"Florida rows: {len(df):,}  columns: {df.shape[1]}  -> {out_path}")
    return df

if __name__ == "__main__":
    load_florida(sys.argv[1])