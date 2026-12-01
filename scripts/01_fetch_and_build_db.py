"""
Fetch real agricultural productivity, input intensity, and water stress data
from the World Bank Open Data API (2000-2024) for India and 9 peer agricultural
economies, normalize into a multi-table SQLite database, and export clean CSVs.

Author: N. Akshit Vinay
"""

from __future__ import annotations

import json
import sqlite3
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
DB_PATH = ROOT / "data" / "agri_water_analytics.db"

COUNTRIES = {
    "IND": ("India", "South Asia", "Lower middle income", "Tropical / Subtropical Monsoon"),
    "CHN": ("China", "East Asia & Pacific", "Upper middle income", "Temperate / Subtropical"),
    "BRA": ("Brazil", "Latin America & Caribbean", "Upper middle income", "Tropical / Savanna"),
    "USA": ("United States", "North America", "High income", "Temperate / Continental"),
    "IDN": ("Indonesia", "East Asia & Pacific", "Upper middle income", "Equatorial / Monsoon"),
    "PAK": ("Pakistan", "South Asia", "Lower middle income", "Arid / Semi-Arid Indus"),
    "BGD": ("Bangladesh", "South Asia", "Lower middle income", "Subtropical Deltaic Monsoon"),
    "VNM": ("Viet Nam", "East Asia & Pacific", "Lower middle income", "Tropical Monsoon"),
    "THA": ("Thailand", "East Asia & Pacific", "Upper middle income", "Tropical Monsoon"),
    "EGY": ("Egypt, Arab Rep.", "Middle East & North Africa", "Lower middle income", "Hyper-Arid Irrigated"),
}

INDICATORS = {
    "AG.YLD.CREL.KG": ("cereal_yield_kg_ha", "Cereal yield", "kg per hectare", "Productivity"),
    "AG.CON.FERT.ZS": ("fertilizer_kg_ha", "Fertilizer consumption", "kg per ha arable land", "Input Intensity"),
    "ER.H2O.FWAG.ZS": ("agri_water_share_pct", "Annual freshwater withdrawals, agriculture", "% of total withdrawal", "Water Use"),
    "ER.H2O.FWST.ZS": ("water_stress_pct", "Level of water stress (freshwater withdrawal / available)", "% of renewable water", "Water Risk"),
    "AG.LND.IRIG.AG.ZS": ("irrigated_land_pct", "Agricultural irrigated land", "% of agricultural land", "Infrastructure"),
    "NV.AGR.TOTL.ZS": ("agri_gdp_pct", "Agriculture, forestry, and fishing value added", "% of GDP", "Macroeconomics"),
    "AG.LND.ARBL.ZS": ("arable_land_pct", "Arable land", "% of land area", "Land Use"),
    "SP.RUR.TOTL.ZS": ("rural_pop_pct", "Rural population", "% of total population", "Demographics"),
}


def fetch_indicator(indicator_code: str, countries_str: str) -> list[dict]:
    url = (
        f"https://api.worldbank.org/v2/country/{countries_str}/indicator/{indicator_code}"
        "?format=json&per_page=1000&date=2000:2024"
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            return payload[1] or []
        except Exception as exc:
            if attempt == 2:
                raise
            print(f"  Retry {attempt + 1} for {indicator_code}: {exc}")
            time.sleep(2)
    return []


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROC_DIR.mkdir(parents=True, exist_ok=True)

    countries_str = ";".join(COUNTRIES.keys())
    long_records: list[dict] = []

    for code, (col_name, desc, unit, category) in INDICATORS.items():
        raw_out = RAW_DIR / f"{code}.json"
        if raw_out.exists() and raw_out.stat().st_size > 10:
            print(f"Using cached {code} ({desc})...")
            rows = json.loads(raw_out.read_text(encoding="utf-8"))
        else:
            print(f"Fetching {code} ({desc})...")
            rows = fetch_indicator(code, countries_str)
            raw_out.write_text(json.dumps(rows, indent=2), encoding="utf-8")

        for r in rows:
            iso3 = r.get("countryiso3code")
            if iso3 not in COUNTRIES:
                continue
            long_records.append(
                {
                    "country_code": iso3,
                    "year": int(r["date"]),
                    "indicator_code": code,
                    "col_name": col_name,
                    "value": r["value"],
                }
            )

    long_df = pd.DataFrame(long_records)
    long_df.to_csv(PROC_DIR / "world_bank_long.csv", index=False)

    wide_df = (
        long_df.pivot_table(
            index=["country_code", "year"],
            columns="col_name",
            values="value",
            aggfunc="first",
        )
        .reset_index()
        .sort_values(["country_code", "year"])
    )
    wide_df.columns.name = None
    wide_df["yield_per_kg_fertilizer"] = (
        wide_df["cereal_yield_kg_ha"] / wide_df["fertilizer_kg_ha"]
    ).round(2)
    wide_df.to_csv(PROC_DIR / "agri_water_panel_2000_2024.csv", index=False)

    countries_df = pd.DataFrame(
        [
            {
                "country_code": k,
                "country_name": v[0],
                "region": v[1],
                "income_group": v[2],
                "agro_climate_zone": v[3],
            }
            for k, v in COUNTRIES.items()
        ]
    )
    countries_df.to_csv(PROC_DIR / "countries.csv", index=False)

    indicators_df = pd.DataFrame(
        [
            {
                "indicator_code": k,
                "metric_column": v[0],
                "indicator_name": v[1],
                "unit": v[2],
                "category": v[3],
            }
            for k, v in INDICATORS.items()
        ]
    )
    indicators_df.to_csv(PROC_DIR / "indicators.csv", index=False)

    if DB_PATH.exists():
        DB_PATH.unlink()

    schema_sql = (ROOT / "sql" / "01_schema.sql").read_text(encoding="utf-8")
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(schema_sql)
        countries_df.to_sql("countries", conn, if_exists="append", index=False)
        indicators_df.to_sql("indicators", conn, if_exists="append", index=False)
        wide_df.to_sql("annual_metrics", conn, if_exists="append", index=False)
        long_df[["country_code", "year", "indicator_code", "value"]].dropna(subset=["value"]).to_sql(
            "indicator_observations", conn, if_exists="append", index=False
        )

    print(f"Saved panel CSV: {len(wide_df)} rows -> {PROC_DIR / 'agri_water_panel_2000_2024.csv'}")
    print(f"Built SQLite DB: {DB_PATH}")


if __name__ == "__main__":
    main()
