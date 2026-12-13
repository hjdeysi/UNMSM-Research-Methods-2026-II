"""Build the modelling table for the OULAD bias audit.

Decisions (taken by the researcher, 13 Dec 2026):
- Unit: one row per student x module-presentation.
- Population: rows whose student unregistered on or before day 28 are dropped,
  because their outcome is already known when a day-28 model would run.
- Rows with missing imd_band ("?") are dropped and reported.
- Label: at_risk = 1 if final_result is Fail or Withdrawn, 0 if Pass or Distinction.
  at_risk = 1 is the FAVORABLE label in the audit (it means "receives tutoring").
- Protected attribute: imd_low = 1 for the most deprived 20% (imd_band 0-10% and 10-20%).
- Features: enrolment data + VLE clicks up to and including day 28 (pre-start days included).
  No assessment scores are used.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
CUTOFF_DAY = 28
KEY = ["code_module", "code_presentation", "id_student"]
MAIN_TYPES = ["resource", "subpage", "oucontent", "url", "forumng", "quiz", "homepage"]


def vle_features() -> pd.DataFrame:
    sites = pd.read_csv(RAW / "vle.csv", usecols=["id_site", "activity_type"])
    sites["atype"] = np.where(sites.activity_type.isin(MAIN_TYPES), sites.activity_type, "other")
    parts = []
    for chunk in pd.read_csv(RAW / "studentVle.csv", chunksize=2_000_000,
                             dtype={"code_module": "category", "code_presentation": "category",
                                    "id_student": "int64", "id_site": "int64",
                                    "date": "int32", "sum_click": "int32"}):
        parts.append(chunk[chunk.date <= CUTOFF_DAY])
    v = pd.concat(parts, ignore_index=True)
    v["code_module"] = v.code_module.astype(str)
    v["code_presentation"] = v.code_presentation.astype(str)
    v = v.merge(sites[["id_site", "atype"]], on="id_site", how="left")
    v["atype"] = v.atype.fillna("other")
    v["period"] = pd.cut(v.date, [-10_000, -1, 6, 13, 20, CUTOFF_DAY],
                         labels=["pre", "w1", "w2", "w3", "w4"])

    g = v.groupby(KEY)
    base = pd.DataFrame({
        "clicks_total": g.sum_click.sum(),
        "active_days": g.date.nunique(),
        "distinct_sites": g.id_site.nunique(),
    })
    by_period = v.pivot_table(index=KEY, columns="period", values="sum_click",
                              aggfunc="sum", fill_value=0, observed=False)
    by_period.columns = [f"clicks_{c}" for c in by_period.columns]
    by_type = v.pivot_table(index=KEY, columns="atype", values="sum_click",
                            aggfunc="sum", fill_value=0)
    by_type.columns = [f"clicks_type_{c}" for c in by_type.columns]
    return base.join(by_period).join(by_type).reset_index()


def build() -> tuple[pd.DataFrame, dict]:
    info = pd.read_csv(RAW / "studentInfo.csv")
    reg = pd.read_csv(RAW / "studentRegistration.csv", na_values="?")
    df = info.merge(reg, on=KEY, how="left")
    log = {"rows_initial": len(df)}

    early = df.date_unregistration.notna() & (df.date_unregistration <= CUTOFF_DAY)
    log["dropped_unregistered_by_day_28"] = int(early.sum())
    df = df[~early]

    miss = df.imd_band.eq("?") | df.imd_band.isna()
    log["dropped_missing_imd"] = int(miss.sum())
    df = df[~miss].copy()

    df["imd_band"] = df.imd_band.str.replace("10-20", "10-20%", regex=False)
    df["imd_low"] = df.imd_band.isin(["0-10%", "10-20%"]).astype(int)
    df["at_risk"] = df.final_result.isin(["Fail", "Withdrawn"]).astype(int)

    df = df.merge(vle_features(), on=KEY, how="left")
    click_cols = [c for c in df.columns if c.startswith(("clicks_", "active_days", "distinct_sites"))]
    df["no_vle_activity"] = df.clicks_total.isna().astype(int)
    df[click_cols] = df[click_cols].fillna(0)
    for c in click_cols:
        df[c] = np.log1p(df[c])

    df["registration_missing"] = df.date_registration.isna().astype(int)
    df["date_registration"] = df.date_registration.fillna(df.date_registration.median())
    log["rows_final"] = len(df)
    log["unique_students"] = int(df.id_student.nunique())
    return df.reset_index(drop=True), log


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    data, log = build()
    data.to_csv(OUT / "oulad_audit_table.csv", index=False)
    for k, v in log.items():
        print(f"{k:32s} {v}")
