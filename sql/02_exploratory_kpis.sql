-- ============================================================================
-- Exploratory Business KPIs: India vs Peer Agricultural Economies
-- Answers:
--   1. How much did India's cereal yield, fertilizer intensity, and water
--      stress shift between 2000 and the latest available year?
--   2. How does India's input efficiency (kg grain per kg fertilizer) compare
--      against major Asian & global peers?
-- ============================================================================

-- Q1: India baseline (2000) vs latest metrics (2022 water / 2024 yield)
SELECT
    c.country_name,
    m.year,
    ROUND(m.cereal_yield_kg_ha, 1)      AS cereal_yield_kg_ha,
    ROUND(m.fertilizer_kg_ha, 1)        AS fertilizer_kg_ha,
    ROUND(m.yield_per_kg_fertilizer, 2) AS kg_yield_per_kg_fert,
    ROUND(m.agri_water_share_pct, 1)    AS agri_water_share_pct,
    ROUND(m.water_stress_pct, 1)        AS water_stress_pct,
    ROUND(m.irrigated_land_pct, 1)      AS irrigated_land_pct,
    ROUND(m.agri_gdp_pct, 1)            AS agri_gdp_pct
FROM annual_metrics m
JOIN countries c ON c.country_code = m.country_code
WHERE m.country_code = 'IND'
  AND m.year IN (2000, 2005, 2010, 2015, 2020, 2022, 2023, 2024)
ORDER BY m.year;

-- Q2: Cross-country benchmark (latest common year with full water + yield = 2022)
SELECT
    c.country_name,
    c.region,
    ROUND(m.cereal_yield_kg_ha, 0)      AS cereal_yield_kg_ha,
    ROUND(m.fertilizer_kg_ha, 1)        AS fertilizer_kg_ha,
    ROUND(m.yield_per_kg_fertilizer, 2) AS kg_yield_per_kg_fert,
    ROUND(m.agri_water_share_pct, 1)    AS agri_water_share_pct,
    ROUND(m.water_stress_pct, 1)        AS water_stress_pct,
    CASE
        WHEN m.water_stress_pct >= 75 THEN 'Critical (>75%)'
        WHEN m.water_stress_pct >= 40 THEN 'High (40-75%)'
        WHEN m.water_stress_pct >= 25 THEN 'Medium (25-40%)'
        ELSE 'Low (<25%)'
    END AS water_risk_tier
FROM annual_metrics m
JOIN countries c ON c.country_code = m.country_code
WHERE m.year = 2022
ORDER BY m.cereal_yield_kg_ha DESC;

-- Q3: Multi-decade percentage change (2000 -> 2022) per country
WITH y2000 AS (
    SELECT * FROM annual_metrics WHERE year = 2000
),
y2022 AS (
    SELECT * FROM annual_metrics WHERE year = 2022
)
SELECT
    c.country_name,
    ROUND(y2000.cereal_yield_kg_ha, 0) AS yield_2000,
    ROUND(y2022.cereal_yield_kg_ha, 0) AS yield_2022,
    ROUND(((y2022.cereal_yield_kg_ha - y2000.cereal_yield_kg_ha) / y2000.cereal_yield_kg_ha) * 100.0, 1) AS yield_growth_pct,
    ROUND(y2000.fertilizer_kg_ha, 1)   AS fert_2000,
    ROUND(y2022.fertilizer_kg_ha, 1)   AS fert_2022,
    ROUND(((y2022.fertilizer_kg_ha - y2000.fertilizer_kg_ha) / y2000.fertilizer_kg_ha) * 100.0, 1) AS fert_growth_pct,
    ROUND(y2000.water_stress_pct, 1)   AS stress_2000,
    ROUND(y2022.water_stress_pct, 1)   AS stress_2022,
    ROUND(y2022.water_stress_pct - y2000.water_stress_pct, 1) AS stress_delta_pp
FROM y2000
JOIN y2022 ON y2000.country_code = y2022.country_code
JOIN countries c ON c.country_code = y2000.country_code
ORDER BY yield_growth_pct DESC;
