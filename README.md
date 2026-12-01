# Agricultural Water Stress & Crop Yield Analysis — India & Global Benchmarks (2000–2024)

> An end-to-end **SQL + Python** data analytics project evaluating whether India's 25-year cereal yield growth is driven by input efficiency or unsustainable freshwater & fertilizer intensification, benchmarked against nine major agricultural economies.

![India Cereal Yield vs Freshwater Stress](images/01_india_yield_vs_water_stress_2000_2024.png)

---

## Table of Contents

- [1. The Business Problem](#1-the-business-problem)
- [2. The Data & Relational Schema](#2-the-data--relational-schema)
- [3. The Analysis & Key Findings](#3-the-analysis--key-findings)
- [4. Actionable Recommendations](#4-actionable-recommendations)
- [5. Limitations & Next Steps](#5-limitations--next-steps)
- [How to Reproduce](#how-to-reproduce)

---

## 1. The Business Problem

Agri-lending institutions, irrigation planners, and precision-agriculture teams need to decide **where capital and agronomic interventions deliver the highest sustainable yield gain per unit of water and fertilizer**.

In India, agriculture consumes **90.4% of total freshwater withdrawals** while supporting food security for over 1.4 billion people. Between 2000 and 2024, cereal yields climbed substantially — but policy and investment teams must answer three critical questions:

1. **Are yield gains becoming more input-efficient or more input-dependent?** (Are farmers getting more grain per kilogram of fertilizer, or hitting diminishing returns?)
2. **How severe is India's freshwater constraint relative to peer agricultural producers?**
3. **Where should precision-agronomy and micro-irrigation investments be prioritized?**

---

## 2. The Data & Relational Schema

This project uses open, citation-quality data pulled directly from the **World Bank Open Data API** across **10 major agricultural economies** (`India`, `China`, `United States`, `Brazil`, `Indonesia`, `Viet Nam`, `Bangladesh`, `Pakistan`, `Thailand`, and `Egypt`) covering **2000–2024**.

- **Storage:** Normalized SQLite database ([`data/agri_water_analytics.db`](data/agri_water_analytics.db)) + reproducible CSV exports ([`data/processed/`](data/processed/))
- **Coverage:** **250 country-year panel rows** (`annual_metrics`) and **1,768 non-null indicator observations** (`indicator_observations`) across **8 World Bank WDI indicators**:

| Indicator Code | Metric | Unit | Latest Year |
|---|---|---|---|
| `AG.YLD.CREL.KG` | Cereal yield | kg per hectare | 2024 |
| `AG.CON.FERT.ZS` | Fertilizer consumption | kg per ha arable land | 2024 |
| `AG.LND.IRIG.AG.ZS` | Agricultural irrigated land | % of agricultural land | 2024 |
| `ER.H2O.FWAG.ZS` | Freshwater withdrawals, agriculture | % of total withdrawal | 2022 |
| `ER.H2O.FWST.ZS` | Level of freshwater stress | % of renewable water | 2022 |
| `NV.AGR.TOTL.ZS` | Agriculture, forestry & fishing value added | % of GDP | 2024 |
| `AG.LND.ARBL.ZS` | Arable land | % of land area | 2024 |
| `SP.RUR.TOTL.ZS` | Rural population | % of total population | 2024 |

### Relational Database Schema

![Database ER Schema Diagram](images/schema_diagram.png)

The schema DDL is defined in [`sql/01_schema.sql`](sql/01_schema.sql), joining `countries` (`1:N`) and `indicators` (`1:N`) to `annual_metrics` and `indicator_observations`.

---

## 3. The Analysis & Key Findings

### Finding 1 — India's Yield Rose +58.8%, but Input Efficiency Dropped -23.2%

Using SQL window functions (`LAG`, `ROWS BETWEEN 4 PRECEDING AND CURRENT ROW`) in [`sql/03_window_growth_analysis.sql`](sql/03_window_growth_analysis.sql) on India's 25-year series:

```sql
WITH india_series AS (
    SELECT
        year,
        cereal_yield_kg_ha,
        fertilizer_kg_ha,
        water_stress_pct,
        LAG(cereal_yield_kg_ha) OVER (ORDER BY year) AS prev_year_yield,
        AVG(cereal_yield_kg_ha) OVER (
            ORDER BY year ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS rolling_5yr_yield
    FROM annual_metrics
    WHERE country_code = 'IND'
)
SELECT
    year,
    ROUND(cereal_yield_kg_ha, 1) AS cereal_yield_kg_ha,
    ROUND(rolling_5yr_yield, 1)  AS rolling_5yr_avg,
    ROUND(((cereal_yield_kg_ha - prev_year_yield) / prev_year_yield) * 100.0, 2) AS yoy_yield_pct
FROM india_series
ORDER BY year;
```

- **Yield growth:** India's cereal yield rose **+58.8%** from **2,287.0 kg/ha (2000)** to **3,632.5 kg/ha (2024)**.
- **Fertilizer surge & diminishing returns:** Fertilizer intensity **more than doubled (+106.9%)** from **103.5 kg/ha (2000)** to **214.1 kg/ha (2024)**, causing partial factor productivity (`yield_per_kg_fertilizer`) to **fall by -23.2%** (from **22.11** to **16.97 kg grain per kg NPK**).
- **Climate/monsoon shock vulnerability:** Severe monsoon-deficit years triggered immediate national yield contractions — notably **2002 (-8.25% YoY)** and **2009 (-3.05% YoY)** — even as irrigated area expanded.

| Year | Cereal Yield (kg/ha) | Fertilizer (kg/ha) | Yield / kg Fertilizer | Agri Water Share (%) | Freshwater Stress (%) | Irrigated Land (%) |
|---:|---:|---:|---:|---:|---:|---:|
| 2000 | 2,287.0 | 103.5 | 22.11 | 91.5% | 62.7% | — |
| 2002 *(Drought)* | 2,225.6 | 100.0 | 22.26 | 91.2% | 65.8% | 31.5% |
| 2010 | 2,666.4 | 179.2 | 14.88 | 90.4% | 66.5% | 34.5% |
| 2015 | 2,852.4 | 170.2 | 16.75 | 90.4% | 66.5% | 38.1% |
| 2020 | 3,391.0 | 210.3 | 16.12 | 90.4% | 66.5% | 42.3% |
| 2022 | 3,564.0 | 193.5 | 18.42 | 90.4% | 66.5% | 43.7% |
| 2024 | 3,632.5 | 214.1 | 16.97 | — | — | 46.2% |

---

### Finding 2 — Structural Shift: Irrigation Expanded to 46.2%, While Agriculture's GDP Share Dropped to 17.6%

![India Agricultural Structural Shift](images/04_india_structural_shift_2000_2024.png)

- **Irrigated land share** climbed **+14.0 percentage points** from **32.2% (2001)** to **46.2% (2024)**, yet **over half (53.8%) of India's agricultural land remains rainfed** — explaining ongoing sensitivity to monsoon anomalies.
- **Agriculture's share of GDP** shifted from **21.6% (2000)** to **17.6% (2024)** while **64.6%** of the population remains rural, underscoring the urgency of raising farm income per drop of water rather than expanding input volume.

---

### Finding 3 — Global Benchmark (2022): India Ranks 8th of 10 in Yield Under High Water Stress

Using [`sql/02_exploratory_kpis.sql`](sql/02_exploratory_kpis.sql) to benchmark all 10 economies on the latest common year with complete water + yield + fertilizer records (**2022**):

![Cross-Country Yield and Fertilizer Efficiency Benchmark](images/02_global_yield_benchmark_2022.png)

![Input Intensity vs Cereal Yield Quadrant](images/03_fertilizer_vs_yield_quadrant_2022.png)

| Country | Cereal Yield (kg/ha) | Fertilizer (kg/ha) | Yield / kg Fertilizer | Agri Water Share (%) | Water Stress (%) | Risk Tier |
|---|---:|---:|---:|---:|---:|---|
| United States | 8,066 | 127.8 | 63.11 | 39.7% | 28.2% | Medium (25–40%) |
| Egypt, Arab Rep. | 7,078 | 572.9 | 12.35 | 79.2% | 141.2% | Critical (>75%) |
| China | 6,386 | 397.2 | 16.08 | 62.1% | 41.5% | High (40–75%) |
| Viet Nam | 5,904 | 418.4 | 14.11 | 94.8% | 18.1% | Low (<25%) |
| Indonesia | 5,393 | 311.1 | 17.34 | 85.2% | 29.7% | Medium (25–40%) |
| Bangladesh | 5,090 | 384.9 | 13.22 | 87.8% | 5.7% | Low (<25%) |
| Brazil | 4,908 | 363.0 | 13.52 | 60.8% | 1.5% | Low (<25%) |
| **India** | **3,564** | **193.5** | **18.42** | **90.4%** | **66.5%** | **High (40–75%)** |
| Pakistan | 3,463 | 146.9 | 23.57 | 94.0% | 110.0% | Critical (>75%) |
| Thailand | 3,087 | 229.4 | 13.46 | 90.4% | 23.0% | Low (<25%) |

- **Benchmark gap:** India's 2022 cereal yield (**3,564 kg/ha**) trails **China (6,386 kg/ha)** by **44.2%** and **Viet Nam (5,904 kg/ha)** by **39.6%**, while operating at **66.5% freshwater stress** (vs Viet Nam's 18.1% and USA's 28.2%).
- **Positive signal:** India achieves better fertilizer productivity (**18.42 kg/kg**) than China (16.08), Viet Nam (14.11), and Egypt (12.35) — meaning India's primary bottleneck is **water-use efficiency, precision nutrient timing, and rainfed yield stability**, not raw fertilizer shortage.

---

## 4. Actionable Recommendations

1. **Shift from blanket fertilizer subsidies to satellite-guided variable-rate application:** Because India's yield per kg of fertilizer has fallen **-23.2%** since 2000 while fertilizer use more than doubled, agri-extension teams should pair soil health cards with Sentinel-2 / UAV NDVI & NDRE vigor zoning to target NPK application only to responsive zones.
2. **Prioritize micro-irrigation (drip/sprinkler) in high-stress basins before expanding gross water withdrawals:** Agriculture already absorbs **90.4%** of freshwater withdrawals at **66.5% national water stress**. Reducing water share toward China's **62.1%** benchmark frees freshwater buffers against El Niño / monsoon droughts without cutting cropped area.
3. **Target the 53.8% rainfed cropland for supplemental water-harvesting & drought-resilient advisories:** Expanding protective irrigation and early-season soil-moisture monitoring (SAR + optical indices) directly mitigates the `-3% to -8%` YoY yield shocks observed during drought years.

---

## 5. Limitations & Next Steps

- **National aggregation masks sub-basin extremes:** National averages hide severe groundwater depletion hotspots (e.g., Punjab, Haryana, parts of Peninsular India) vs water-surplus eastern basins. Next step: disaggregate to district/watershed level using **Sentinel-2 MNDWI surface-water time series** and **Copernicus DEM** (as implemented in my companion repos [`MNDWI-Water-Mapping-Prayagraj-2024-2026-`](https://github.com/virahitvin8/MNDWI-Water-Mapping-Prayagraj-2024-2026-) and [`seva-gis`](https://github.com/virahitvin8/seva-gis)).
- **Reporting lag on water indicators:** World Bank WDI freshwater withdrawal and water stress series (`ER.H2O.FWAG.ZS`, `ER.H2O.FWST.ZS`) currently report through **2022**, whereas cereal yield and fertilizer extend through **2024**.
- **Crop-mix & seasonal granularity:** `AG.YLD.CREL.KG` aggregates Kharif rice, Rabi wheat, and coarse cereals. Splitting by crop season and pairing with IMD gridded rainfall would sharpen drought-elasticity modeling.

---

## How to Reproduce

```bash
git clone https://github.com/virahitvin8/Agricultural-Water-Stress-and-Crop-Yield-Analysis-India-2000-2024.git
cd Agricultural-Water-Stress-and-Crop-Yield-Analysis-India-2000-2024
pip install -r requirements.txt

# 1. Fetch World Bank data (or use cached JSON in data/raw/) and build SQLite DB
python3 scripts/01_fetch_and_build_db.py

# 2. Run SQL KPIs & regenerate ER schema + all 4 charts
python3 scripts/02_analyze_and_plot.py
```

### Repository Structure

```text
├── data/
│   ├── agri_water_analytics.db        # Normalized SQLite database (4 tables)
│   ├── raw/                           # Raw World Bank Open Data JSON responses
│   └── processed/                     # Clean long & wide CSVs + 2022 benchmark table
├── images/
│   ├── schema_diagram.png             # Relational ER schema diagram
│   ├── 01_india_yield_vs_water_stress_2000_2024.png
│   ├── 02_global_yield_benchmark_2022.png
│   ├── 03_fertilizer_vs_yield_quadrant_2022.png
│   └── 04_india_structural_shift_2000_2024.png
├── scripts/
│   ├── 01_fetch_and_build_db.py       # API ingestion + SQLite normalization
│   └── 02_analyze_and_plot.py         # SQL queries + visualization pipeline
├── sql/
│   ├── 01_schema.sql                  # DDL with primary & foreign keys
│   ├── 02_exploratory_kpis.sql        # Country benchmarks & multi-decade deltas
│   └── 03_window_growth_analysis.sql  # YoY shocks, rolling means & period buckets
├── LICENSE
└── requirements.txt
```

---

**Author:** **N. Akshit Vinay** — M.Sc Remote Sensing & GIS (SHUATS, 10.0 CGPA) · B.Sc (Hons.) Agriculture · CSIR-NGRI Trained  
[Portfolio](https://virahitvin8.github.io) · [GitHub](https://github.com/virahitvin8) · [LinkedIn](https://www.linkedin.com/in/neelam-akshit-vinay-b18554322) · [akshitvinay4636@gmail.com](mailto:akshitvinay4636@gmail.com)
