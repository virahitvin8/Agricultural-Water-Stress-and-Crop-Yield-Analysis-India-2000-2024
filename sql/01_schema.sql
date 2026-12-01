-- ============================================================================
-- Schema Definition: Agricultural Water Stress & Crop Yield Analytics (2000-2024)
-- Database: SQLite 3
-- Author: N. Akshit Vinay
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS indicator_observations;
DROP TABLE IF EXISTS annual_metrics;
DROP TABLE IF EXISTS indicators;
DROP TABLE IF EXISTS countries;

CREATE TABLE countries (
    country_code      TEXT PRIMARY KEY,
    country_name      TEXT NOT NULL,
    region            TEXT NOT NULL,
    income_group      TEXT NOT NULL,
    agro_climate_zone TEXT NOT NULL
);

CREATE TABLE indicators (
    indicator_code TEXT PRIMARY KEY,
    metric_column  TEXT NOT NULL UNIQUE,
    indicator_name TEXT NOT NULL,
    unit           TEXT NOT NULL,
    category       TEXT NOT NULL
);

CREATE TABLE annual_metrics (
    country_code            TEXT NOT NULL,
    year                    INTEGER NOT NULL,
    agri_gdp_pct            REAL,
    agri_water_share_pct    REAL,
    arable_land_pct         REAL,
    cereal_yield_kg_ha      REAL,
    fertilizer_kg_ha        REAL,
    irrigated_land_pct      REAL,
    rural_pop_pct           REAL,
    water_stress_pct        REAL,
    yield_per_kg_fertilizer REAL,
    PRIMARY KEY (country_code, year),
    FOREIGN KEY (country_code) REFERENCES countries(country_code)
);

CREATE TABLE indicator_observations (
    country_code   TEXT NOT NULL,
    year           INTEGER NOT NULL,
    indicator_code TEXT NOT NULL,
    value          REAL NOT NULL,
    PRIMARY KEY (country_code, year, indicator_code),
    FOREIGN KEY (country_code) REFERENCES countries(country_code),
    FOREIGN KEY (indicator_code) REFERENCES indicators(indicator_code)
);

CREATE INDEX idx_annual_metrics_year ON annual_metrics(year);
CREATE INDEX idx_obs_indicator_year ON indicator_observations(indicator_code, year);
