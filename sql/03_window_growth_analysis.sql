-- ============================================================================
-- Window Functions & Efficiency Diagnostics (2000-2024)
-- Answers:
--   1. Year-over-Year (YoY) yield volatility and 5-year rolling yield trend
--      for India (identifying climate/monsoon shock years).
--   2. Yield-per-kg-fertilizer trajectory and peer ranking over time.
-- ============================================================================

-- Q1: India YoY cereal yield growth + 5-year rolling average
WITH india_series AS (
    SELECT
        year,
        cereal_yield_kg_ha,
        fertilizer_kg_ha,
        water_stress_pct,
        irrigated_land_pct,
        LAG(cereal_yield_kg_ha) OVER (ORDER BY year) AS prev_year_yield,
        AVG(cereal_yield_kg_ha) OVER (
            ORDER BY year
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS rolling_5yr_yield
    FROM annual_metrics
    WHERE country_code = 'IND'
)
SELECT
    year,
    ROUND(cereal_yield_kg_ha, 1) AS cereal_yield_kg_ha,
    ROUND(rolling_5yr_yield, 1)  AS rolling_5yr_avg,
    ROUND(
        ((cereal_yield_kg_ha - prev_year_yield) / prev_year_yield) * 100.0,
        2
    ) AS yoy_yield_pct,
    ROUND(fertilizer_kg_ha, 1)   AS fertilizer_kg_ha,
    ROUND(water_stress_pct, 1)   AS water_stress_pct,
    ROUND(irrigated_land_pct, 1) AS irrigated_land_pct
FROM india_series
ORDER BY year;

-- Q2: Decadal comparison of input efficiency & water stress by country
WITH periods AS (
    SELECT
        country_code,
        CASE
            WHEN year BETWEEN 2000 AND 2007 THEN '2000-2007'
            WHEN year BETWEEN 2008 AND 2015 THEN '2008-2015'
            ELSE '2016-2024'
        END AS period_bucket,
        cereal_yield_kg_ha,
        fertilizer_kg_ha,
        water_stress_pct,
        yield_per_kg_fertilizer
    FROM annual_metrics
)
SELECT
    c.country_name,
    p.period_bucket,
    ROUND(AVG(p.cereal_yield_kg_ha), 0)      AS avg_yield_kg_ha,
    ROUND(AVG(p.fertilizer_kg_ha), 1)        AS avg_fert_kg_ha,
    ROUND(AVG(p.yield_per_kg_fertilizer), 2) AS avg_yield_per_kg_fert,
    ROUND(AVG(p.water_stress_pct), 1)        AS avg_water_stress_pct
FROM periods p
JOIN countries c ON c.country_code = p.country_code
GROUP BY c.country_name, p.period_bucket
ORDER BY c.country_name, p.period_bucket;
