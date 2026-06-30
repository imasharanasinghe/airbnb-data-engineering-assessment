-- =============================================================
-- analytical_queries.sql
-- Key Analytical Use Cases against the Star Schema
-- Database: DuckDB (airbnb.duckdb)
--
-- Sections:
--   A. Pricing Analysis
--   B. Occupancy & Revenue Analysis
--   C. Host & Supply Analysis
--   D. Review & Demand Analysis
--   E. Geographic & Neighbourhood Analysis
--   F. Temporal & Seasonal Analysis
--   G. Business Intelligence Queries
--
-- Author     : Imasha
-- Assignment : Expernetic Data Engineer Intern
-- City       : Bangkok, Thailand
-- =============================================================


-- =============================================================
-- A. PRICING ANALYSIS
-- =============================================================

-- A1. Average, median, min, max price by room type
-- Business use: Understanding price positioning per listing category
SELECT
    r.room_type,
    COUNT(*)                            AS listing_count,
    ROUND(AVG(f.price), 2)             AS avg_price,
    ROUND(MEDIAN(f.price), 2)          AS median_price,
    ROUND(MIN(f.price), 2)             AS min_price,
    ROUND(MAX(f.price), 2)             AS max_price,
    ROUND(STDDEV(f.price), 2)          AS price_stddev
FROM fact_listings f
JOIN dim_room r ON f.room_key = r.room_key
WHERE f.price IS NOT NULL
  AND f.price_flag = 'OK'
GROUP BY r.room_type
ORDER BY avg_price DESC;


-- A2. Price distribution by neighbourhood (top 15 by listing count)
-- Business use: Identify premium vs budget neighbourhoods
SELECT
    l.neighbourhood_cleansed,
    COUNT(*)                            AS listing_count,
    ROUND(AVG(f.price), 2)             AS avg_price,
    ROUND(MEDIAN(f.price), 2)          AS median_price,
    ROUND(PERCENTILE_CONT(0.25)
          WITHIN GROUP (ORDER BY f.price), 2) AS p25_price,
    ROUND(PERCENTILE_CONT(0.75)
          WITHIN GROUP (ORDER BY f.price), 2) AS p75_price,
    ROUND(AVG(f.review_scores_rating), 3)     AS avg_rating
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
WHERE f.price IS NOT NULL
  AND f.price_flag = 'OK'
GROUP BY l.neighbourhood_cleansed
ORDER BY listing_count DESC
LIMIT 15;


-- A3. Weekend vs Weekday price premium by room type
-- Business use: Helps hosts set dynamic pricing strategies
SELECT
    r.room_type,
    ROUND(AVG(f.avg_price_weekend), 2)        AS avg_weekend_price,
    ROUND(AVG(f.avg_price_weekday), 2)        AS avg_weekday_price,
    ROUND(AVG(f.weekend_price_premium_pct), 2) AS avg_premium_pct,
    COUNT(*)                                   AS listing_count
FROM fact_listings f
JOIN dim_room r ON f.room_key = r.room_key
WHERE f.avg_price_weekend IS NOT NULL
  AND f.avg_price_weekday IS NOT NULL
GROUP BY r.room_type
ORDER BY avg_premium_pct DESC;


-- A4. Price vs neighbourhood median — identifying over/underpriced listings
-- Business use: Revenue optimization for hosts
SELECT
    f.listing_id,
    l.neighbourhood_cleansed,
    r.room_type,
    ROUND(f.price, 2)                          AS listing_price,
    ROUND(l.median_price_neighbourhood, 2)     AS neighbourhood_median,
    ROUND(f.price_vs_neighbourhood_pct, 2)     AS pct_vs_median,
    CASE
        WHEN f.price_vs_neighbourhood_pct > 50  THEN 'Significantly Overpriced'
        WHEN f.price_vs_neighbourhood_pct > 20  THEN 'Overpriced'
        WHEN f.price_vs_neighbourhood_pct < -20 THEN 'Underpriced'
        WHEN f.price_vs_neighbourhood_pct < -50 THEN 'Significantly Underpriced'
        ELSE 'Fairly Priced'
    END                                        AS price_position
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_room r     ON f.room_key     = r.room_key
WHERE f.price IS NOT NULL
  AND f.price_flag = 'OK'
ORDER BY f.price_vs_neighbourhood_pct DESC
LIMIT 20;


-- A5. Price per bedroom analysis
-- Business use: True value comparison across listing sizes
SELECT
    r.room_type,
    f.bedrooms,
    COUNT(*)                                AS listing_count,
    ROUND(AVG(f.price), 2)                 AS avg_total_price,
    ROUND(AVG(f.price_per_bedroom), 2)     AS avg_price_per_bedroom,
    ROUND(MEDIAN(f.price_per_bedroom), 2)  AS median_price_per_bedroom
FROM fact_listings f
JOIN dim_room r ON f.room_key = r.room_key
WHERE f.price_per_bedroom IS NOT NULL
  AND f.bedrooms > 0
  AND f.price_flag = 'OK'
GROUP BY r.room_type, f.bedrooms
ORDER BY r.room_type, f.bedrooms;


-- =============================================================
-- B. OCCUPANCY & REVENUE ANALYSIS
-- =============================================================

-- B1. Occupancy rate by room type
-- Business use: Understanding demand patterns per listing type
SELECT
    r.room_type,
    COUNT(*)                                    AS listing_count,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(MEDIAN(f.occupancy_rate) * 100, 2)   AS median_occupancy_pct,
    ROUND(MAX(f.occupancy_rate) * 100, 2)      AS max_occupancy_pct
FROM fact_listings f
JOIN dim_room r ON f.room_key = r.room_key
WHERE f.occupancy_rate IS NOT NULL
GROUP BY r.room_type
ORDER BY avg_occupancy_pct DESC;


-- B2. Estimated annual revenue by room type and neighbourhood
-- Business use: Investment analysis — where should hosts list?
SELECT
    l.neighbourhood_cleansed,
    r.room_type,
    COUNT(*)                                          AS listing_count,
    ROUND(AVG(f.estimated_annual_revenue), 2)        AS avg_annual_revenue,
    ROUND(MEDIAN(f.estimated_annual_revenue), 2)     AS median_annual_revenue,
    ROUND(AVG(f.occupancy_rate) * 100, 2)            AS avg_occupancy_pct,
    ROUND(AVG(f.avg_price_calendar), 2)              AS avg_daily_rate
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_room r     ON f.room_key     = r.room_key
WHERE f.estimated_annual_revenue IS NOT NULL
  AND f.estimated_annual_revenue > 0
GROUP BY l.neighbourhood_cleansed, r.room_type
ORDER BY avg_annual_revenue DESC
LIMIT 20;


-- B3. Top 10 highest revenue listings
-- Business use: Benchmark best-performing listings
SELECT
    f.listing_id,
    l.neighbourhood_cleansed,
    r.room_type,
    p.property_type,
    f.bedrooms,
    ROUND(f.price, 2)                          AS nightly_price,
    ROUND(f.occupancy_rate * 100, 2)           AS occupancy_pct,
    ROUND(f.estimated_annual_revenue, 2)       AS est_annual_revenue,
    ROUND(f.review_scores_rating, 2)           AS rating
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_room r     ON f.room_key     = r.room_key
JOIN dim_property p ON f.property_key = p.property_key
WHERE f.estimated_annual_revenue IS NOT NULL
  AND f.record_valid = TRUE
ORDER BY f.estimated_annual_revenue DESC
LIMIT 10;


-- B4. Peak price month distribution
-- Business use: Seasonal pricing strategy for hosts
SELECT
    f.peak_price_month,
    d_month.month_name,
    d_month.season,
    COUNT(*)                            AS listings_with_peak,
    ROUND(AVG(f.price), 2)             AS avg_base_price
FROM fact_listings f
JOIN dim_date d_month
  ON d_month.month = f.peak_price_month
  AND d_month.year = 2025
  AND d_month.day_of_month = 1
WHERE f.peak_price_month IS NOT NULL
GROUP BY f.peak_price_month, d_month.month_name, d_month.season
ORDER BY f.peak_price_month;


-- =============================================================
-- C. HOST & SUPPLY ANALYSIS
-- =============================================================

-- C1. Commercial vs casual host comparison
-- Business use: Market concentration and fairness analysis
SELECT
    CASE
        WHEN h.host_is_commercial THEN 'Commercial Host (>1 listing)'
        ELSE 'Casual Host (1 listing)'
    END                                         AS host_type,
    COUNT(DISTINCT h.host_id)                  AS host_count,
    COUNT(*)                                    AS listing_count,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER (), 2)            AS pct_of_listings,
    ROUND(AVG(f.price), 2)                     AS avg_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(AVG(f.review_scores_rating), 3)      AS avg_rating,
    ROUND(AVG(f.estimated_annual_revenue), 2)  AS avg_annual_revenue
FROM fact_listings f
JOIN dim_host h ON f.host_key = h.host_key
GROUP BY h.host_is_commercial
ORDER BY listing_count DESC;


-- C2. Superhost performance vs non-superhost
-- Business use: Validates the superhost program's value
SELECT
    CASE
        WHEN h.host_is_superhost THEN 'Superhost'
        ELSE 'Regular Host'
    END                                         AS host_status,
    COUNT(*)                                    AS listing_count,
    ROUND(AVG(f.price), 2)                     AS avg_price,
    ROUND(AVG(f.review_scores_rating), 3)      AS avg_rating,
    ROUND(AVG(f.review_scores_cleanliness), 3) AS avg_cleanliness,
    ROUND(AVG(f.review_scores_communication),3) AS avg_communication,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(AVG(f.estimated_annual_revenue), 2)  AS avg_annual_revenue
FROM fact_listings f
JOIN dim_host h ON f.host_key = h.host_key
WHERE h.host_is_superhost IS NOT NULL
GROUP BY h.host_is_superhost
ORDER BY avg_rating DESC;


-- C3. Host portfolio size distribution (power law analysis)
-- Business use: Understanding market concentration
SELECT
    host_portfolio_size,
    COUNT(*)                            AS host_count,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER (), 2)    AS pct_of_hosts,
    SUM(listing_count)                 AS total_listings_controlled,
    ROUND(SUM(listing_count) * 100.0 /
          SUM(SUM(listing_count)) OVER (), 2) AS pct_of_market
FROM (
    SELECT
        h.host_id,
        h.host_listings_count,
        COUNT(*) AS listing_count,
        CASE
            WHEN h.host_listings_count = 1      THEN '1 listing'
            WHEN h.host_listings_count <= 5     THEN '2–5 listings'
            WHEN h.host_listings_count <= 10    THEN '6–10 listings'
            WHEN h.host_listings_count <= 50    THEN '11–50 listings'
            ELSE '50+ listings'
        END AS host_portfolio_size
    FROM fact_listings f
    JOIN dim_host h ON f.host_key = h.host_key
    GROUP BY h.host_id, h.host_listings_count
) sub
GROUP BY host_portfolio_size
ORDER BY
    CASE host_portfolio_size
        WHEN '1 listing'       THEN 1
        WHEN '2–5 listings'    THEN 2
        WHEN '6–10 listings'   THEN 3
        WHEN '11–50 listings'  THEN 4
        WHEN '50+ listings'    THEN 5
    END;


-- C4. Host tenure vs pricing strategy
-- Business use: Do experienced hosts charge more?
SELECT
    CASE
        WHEN h.host_tenure_years < 1  THEN '< 1 year'
        WHEN h.host_tenure_years < 3  THEN '1–3 years'
        WHEN h.host_tenure_years < 5  THEN '3–5 years'
        WHEN h.host_tenure_years < 10 THEN '5–10 years'
        ELSE '10+ years'
    END                                         AS tenure_band,
    COUNT(*)                                    AS listing_count,
    ROUND(AVG(f.price), 2)                     AS avg_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(AVG(f.review_scores_rating), 3)      AS avg_rating,
    ROUND(AVG(f.review_frequency), 4)          AS avg_review_frequency
FROM fact_listings f
JOIN dim_host h ON f.host_key = h.host_key
WHERE h.host_tenure_years IS NOT NULL
  AND h.host_tenure_years >= 0
GROUP BY tenure_band
ORDER BY
    CASE tenure_band
        WHEN '< 1 year'    THEN 1
        WHEN '1–3 years'   THEN 2
        WHEN '3–5 years'   THEN 3
        WHEN '5–10 years'  THEN 4
        WHEN '10+ years'   THEN 5
    END;


-- =============================================================
-- D. REVIEW & DEMAND ANALYSIS
-- =============================================================

-- D1. Review score distribution and rating inflation check
-- Business use: Are review scores meaningful or inflated?
SELECT
    score_band,
    COUNT(*)                            AS listing_count,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER (), 2)    AS pct_of_listings,
    ROUND(AVG(sub.price), 2)            AS avg_price,
    ROUND(AVG(sub.occupancy_rate)*100,2) AS avg_occupancy_pct
FROM (
    SELECT
        f.*,
        CASE
            WHEN f.review_scores_rating >= 4.9 THEN '4.9–5.0 (Top Rated)'
            WHEN f.review_scores_rating >= 4.5 THEN '4.5–4.89'
            WHEN f.review_scores_rating >= 4.0 THEN '4.0–4.49'
            WHEN f.review_scores_rating >= 3.0 THEN '3.0–3.99'
            WHEN f.review_scores_rating IS NOT NULL THEN 'Below 3.0'
            ELSE 'No Rating'
        END AS score_band
    FROM fact_listings f
) sub
GROUP BY score_band
ORDER BY
    CASE score_band
        WHEN '4.9–5.0 (Top Rated)' THEN 1
        WHEN '4.5–4.89'            THEN 2
        WHEN '4.0–4.49'            THEN 3
        WHEN '3.0–3.99'            THEN 4
        WHEN 'Below 3.0'           THEN 5
        WHEN 'No Rating'           THEN 6
    END;


-- D2. Relationship between review count and price
-- Business use: Do popular listings charge more?
SELECT
    review_count_band,
    COUNT(*)                            AS listing_count,
    ROUND(AVG(sub.price), 2)             AS avg_price,
    ROUND(AVG(sub.review_scores_rating),3) AS avg_rating,
    ROUND(AVG(sub.occupancy_rate)*100,2) AS avg_occupancy_pct,
    ROUND(AVG(sub.estimated_annual_revenue),2) AS avg_annual_revenue
FROM (
    SELECT
        f.*,
        CASE
            WHEN f.number_of_reviews = 0        THEN '0 reviews'
            WHEN f.number_of_reviews <= 5       THEN '1–5 reviews'
            WHEN f.number_of_reviews <= 10      THEN '6–10 reviews'
            WHEN f.number_of_reviews <= 50      THEN '11–50 reviews'
            WHEN f.number_of_reviews <= 100     THEN '51–100 reviews'
            ELSE '100+ reviews'
        END AS review_count_band
    FROM fact_listings f
) sub
GROUP BY review_count_band
ORDER BY
    CASE review_count_band
        WHEN '0 reviews'    THEN 1
        WHEN '1–5 reviews'  THEN 2
        WHEN '6–10 reviews' THEN 3
        WHEN '11–50 reviews' THEN 4
        WHEN '51–100 reviews' THEN 5
        WHEN '100+ reviews' THEN 6
    END;


-- D3. Listings with high review count but low scores
-- Business use: Flag underperforming but popular listings
SELECT
    f.listing_id,
    l.neighbourhood_cleansed,
    r.room_type,
    f.number_of_reviews,
    ROUND(f.review_scores_rating, 2)        AS rating,
    ROUND(f.review_scores_cleanliness, 2)   AS cleanliness,
    ROUND(f.review_scores_communication, 2) AS communication,
    ROUND(f.price, 2)                       AS price,
    ROUND(f.occupancy_rate * 100, 2)        AS occupancy_pct
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_room r     ON f.room_key     = r.room_key
WHERE f.number_of_reviews > 20
  AND f.review_scores_rating < 4.0
  AND f.review_scores_rating IS NOT NULL
ORDER BY f.number_of_reviews DESC
LIMIT 20;


-- D4. Review frequency as demand proxy
-- Business use: Identify high-demand listings by activity
SELECT
    l.neighbourhood_cleansed,
    COUNT(*)                                AS listing_count,
    ROUND(AVG(f.review_frequency), 4)      AS avg_reviews_per_month,
    ROUND(AVG(f.number_of_reviews), 1)     AS avg_total_reviews,
    ROUND(AVG(f.price), 2)                 AS avg_price
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
WHERE f.review_frequency IS NOT NULL
GROUP BY l.neighbourhood_cleansed
ORDER BY avg_reviews_per_month DESC
LIMIT 15;


-- =============================================================
-- E. GEOGRAPHIC & NEIGHBOURHOOD ANALYSIS
-- =============================================================

-- E1. Full neighbourhood scorecard
-- Business use: Market overview for investors and operators
SELECT
    l.neighbourhood_cleansed,
    COUNT(*)                                        AS listing_count,
    ROUND(AVG(f.price), 2)                         AS avg_price,
    ROUND(MEDIAN(f.price), 2)                      AS median_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)          AS avg_occupancy_pct,
    ROUND(AVG(f.estimated_annual_revenue), 2)      AS avg_annual_revenue,
    ROUND(AVG(f.review_scores_rating), 3)          AS avg_rating,
    ROUND(AVG(f.review_frequency), 3)              AS avg_demand_proxy,
    ROUND(
        SUM(CASE WHEN r.room_type = 'Entire Home/Apt'
                 THEN 1 ELSE 0 END) * 100.0 /
        COUNT(*), 2
    )                                              AS pct_entire_home
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_room r     ON f.room_key     = r.room_key
WHERE f.price_flag = 'OK'
  AND f.geo_valid  = TRUE
GROUP BY l.neighbourhood_cleansed
ORDER BY avg_annual_revenue DESC NULLS LAST;


-- E2. Property type concentration by neighbourhood
-- Business use: Understanding supply mix per area
SELECT
    l.neighbourhood_cleansed,
    p.property_type,
    COUNT(*)                            AS listing_count,
    ROUND(COUNT(*) * 100.0 /
          SUM(COUNT(*)) OVER
          (PARTITION BY l.neighbourhood_cleansed), 2) AS pct_in_neighbourhood
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
JOIN dim_property p ON f.property_key = p.property_key
GROUP BY l.neighbourhood_cleansed, p.property_type
ORDER BY l.neighbourhood_cleansed, listing_count DESC;


-- =============================================================
-- F. TEMPORAL & SEASONAL ANALYSIS
-- =============================================================

-- F1. Price trends by Bangkok season
-- Business use: Seasonal revenue planning
SELECT
    d.season,
    d.month_name,
    d.month,
    COUNT(DISTINCT f.listing_id)            AS active_listings,
    ROUND(AVG(f.avg_price_calendar), 2)    AS avg_daily_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)  AS avg_occupancy_pct
FROM fact_listings f
JOIN dim_date d
  ON d.month = f.peak_price_month
  AND d.year = 2025
  AND d.day_of_month = 1
WHERE f.peak_price_month IS NOT NULL
GROUP BY d.season, d.month_name, d.month
ORDER BY d.month;


-- F2. Minimum nights policy analysis
-- Business use: Do longer-stay policies affect occupancy?
SELECT
    CASE
        WHEN f.minimum_nights = 1      THEN '1 night'
        WHEN f.minimum_nights <= 3     THEN '2–3 nights'
        WHEN f.minimum_nights <= 7     THEN '4–7 nights'
        WHEN f.minimum_nights <= 30    THEN '8–30 nights'
        ELSE '30+ nights'
    END                                         AS min_night_policy,
    COUNT(*)                                    AS listing_count,
    ROUND(AVG(f.price), 2)                     AS avg_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(AVG(f.review_scores_rating), 3)      AS avg_rating
FROM fact_listings f
WHERE f.minimum_nights IS NOT NULL
GROUP BY min_night_policy
ORDER BY
    CASE min_night_policy
        WHEN '1 night'     THEN 1
        WHEN '2–3 nights'  THEN 2
        WHEN '4–7 nights'  THEN 3
        WHEN '8–30 nights' THEN 4
        WHEN '30+ nights'  THEN 5
    END;


-- =============================================================
-- G. BUSINESS INTELLIGENCE QUERIES
-- =============================================================

-- G1. Market overview dashboard KPIs
-- Business use: Executive summary numbers
SELECT
    COUNT(*)                                        AS total_listings,
    COUNT(DISTINCT h.host_id)                      AS total_hosts,
    ROUND(AVG(f.price), 2)                         AS avg_nightly_price,
    ROUND(MEDIAN(f.price), 2)                      AS median_nightly_price,
    ROUND(AVG(f.occupancy_rate) * 100, 2)          AS avg_occupancy_pct,
    ROUND(AVG(f.estimated_annual_revenue), 2)      AS avg_annual_revenue,
    ROUND(AVG(f.review_scores_rating), 3)          AS avg_rating,
    SUM(f.number_of_reviews)                       AS total_reviews,
    COUNT(DISTINCT l.neighbourhood_cleansed)       AS total_neighbourhoods,
    ROUND(
        SUM(CASE WHEN h.host_is_superhost THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                              AS pct_superhost_listings,
    ROUND(
        SUM(CASE WHEN h.host_is_commercial THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                              AS pct_commercial_host_listings
FROM fact_listings f
JOIN dim_host h     ON f.host_key     = h.host_key
JOIN dim_location l ON f.location_key = l.location_key
WHERE f.price_flag = 'OK'
  AND f.record_valid = TRUE;


-- G2. Investment opportunity score per neighbourhood
-- Business use: Where should a new host list?
-- Score = normalized (revenue × rating × occupancy)
SELECT
    sub.neighbourhood_cleansed,
    listing_count,
    avg_price,
    avg_occupancy_pct,
    avg_annual_revenue,
    avg_rating,
    -- Composite opportunity score (0–100)
    ROUND(
        (avg_occupancy_pct / 100.0 * 40) +
        (LEAST(avg_annual_revenue / 500000.0, 1) * 40) +
        (COALESCE(avg_rating / 5.0, 0) * 20),
    2) AS opportunity_score
FROM (
    SELECT
        l.neighbourhood_cleansed,
        COUNT(*)                                    AS listing_count,
        ROUND(AVG(f.price), 2)                     AS avg_price,
        ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
        ROUND(AVG(f.estimated_annual_revenue), 2)  AS avg_annual_revenue,
        ROUND(AVG(f.review_scores_rating), 3)      AS avg_rating
    FROM fact_listings f
    JOIN dim_location l ON f.location_key = l.location_key
    WHERE f.price_flag  = 'OK'
      AND f.record_valid = TRUE
      AND f.estimated_annual_revenue IS NOT NULL
    GROUP BY l.neighbourhood_cleansed
    HAVING COUNT(*) >= 10
) sub
ORDER BY opportunity_score DESC
LIMIT 15;


-- G3. Underserved neighbourhoods (high demand, low supply)
-- Business use: Market gap identification
SELECT
    l.neighbourhood_cleansed,
    COUNT(*)                                    AS current_listings,
    ROUND(AVG(f.occupancy_rate) * 100, 2)      AS avg_occupancy_pct,
    ROUND(AVG(f.review_frequency), 3)          AS avg_demand_proxy,
    ROUND(AVG(f.price), 2)                     AS avg_price,
    ROUND(AVG(f.estimated_annual_revenue), 2)  AS avg_annual_revenue
FROM fact_listings f
JOIN dim_location l ON f.location_key = l.location_key
WHERE f.record_valid = TRUE
GROUP BY l.neighbourhood_cleansed
HAVING avg_occupancy_pct > 60
   AND COUNT(*) < 100
ORDER BY avg_occupancy_pct DESC;