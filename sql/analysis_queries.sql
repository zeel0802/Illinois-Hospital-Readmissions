-- Query 1: Weighted readmission rate by condition
SELECT
    condition,
    COUNT(DISTINCT facility_id) AS reporting_hospitals,
    ROUND(SUM(score * denominator) / SUM(denominator), 2)
        AS weighted_readmission_rate
FROM joined_readmissions_risk
WHERE score IS NOT NULL
  AND denominator IS NOT NULL
GROUP BY condition
ORDER BY weighted_readmission_rate DESC;

-- Query 2: Hospital-wide readmissions by community-risk quartile
SELECT
    community_risk_quartile,
    COUNT(DISTINCT facility_id) AS reporting_hospitals,
    ROUND(SUM(score * denominator) / SUM(denominator), 2)
        AS weighted_readmission_rate
FROM joined_readmissions_risk
WHERE condition = 'Hospital-wide'
  AND score IS NOT NULL
  AND denominator IS NOT NULL
GROUP BY community_risk_quartile
ORDER BY
    CASE community_risk_quartile
        WHEN 'Lowest risk' THEN 1
        WHEN 'Lower-middle risk' THEN 2
        WHEN 'Upper-middle risk' THEN 3
        WHEN 'Highest risk' THEN 4
    END;

-- Query 3: Hospital-wide readmissions by CMS overall rating
SELECT
    overall_rating,
    COUNT(DISTINCT facility_id) AS reporting_hospitals,
    ROUND(SUM(score * denominator) / SUM(denominator), 2)
        AS weighted_readmission_rate
FROM joined_readmissions_risk
WHERE condition = 'Hospital-wide'
  AND score IS NOT NULL
  AND denominator IS NOT NULL
  AND overall_rating IS NOT NULL
GROUP BY overall_rating
ORDER BY overall_rating;
-- Query 4: Rank hospitals by hospital-wide readmission rate
SELECT
    facility_name,
    city,
    county,
    denominator,
    score AS hospital_wide_readmission_rate,
    RANK() OVER (ORDER BY score DESC) AS readmission_rank
FROM joined_readmissions_risk
WHERE condition = 'Hospital-wide'
  AND score IS NOT NULL
  AND denominator >= 500
ORDER BY readmission_rank
LIMIT 10;

-- Query 5: Join the separate tables and compare heart failure by ownership
SELECT
    h.hospital_ownership,
    COUNT(DISTINCT r.facility_id) AS reporting_hospitals,
    ROUND(SUM(r.score * r.denominator) / SUM(r.denominator), 2)
        AS weighted_readmission_rate
FROM readmissions AS r
JOIN hospital_info AS h
    ON r.facility_id = h.facility_id
JOIN county_health_risk AS c
    ON r.county_key = c.county_key
WHERE r.condition = 'Heart failure'
  AND r.score IS NOT NULL
  AND r.denominator IS NOT NULL
GROUP BY h.hospital_ownership
ORDER BY weighted_readmission_rate DESC;

-- Query 6: Use a CTE to count hospitals above each condition average
WITH condition_averages AS (
    SELECT
        condition,
        SUM(score * denominator) / SUM(denominator) AS weighted_average
    FROM joined_readmissions_risk
    WHERE score IS NOT NULL
      AND denominator IS NOT NULL
    GROUP BY condition
)
SELECT
    j.condition,
    ROUND(a.weighted_average, 2) AS weighted_average,
    COUNT(DISTINCT j.facility_id) AS hospitals_above_average
FROM joined_readmissions_risk AS j
JOIN condition_averages AS a
    ON j.condition = a.condition
WHERE j.score > a.weighted_average
GROUP BY j.condition, a.weighted_average
ORDER BY j.condition;