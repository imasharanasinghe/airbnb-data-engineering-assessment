-- =============================================================
-- schema.sql
-- Star Schema Design for Airbnb Bangkok Analytics
-- Database: DuckDB
--
-- Fact Table  : fact_listings
-- Dimensions  : dim_host, dim_location, dim_room, dim_date, dim_property
--
-- Author      : Imasha
-- Assignment  : Expernetic Data Engineer Intern
-- City        : Bangkok, Thailand
-- =============================================================


-- =============================================================
-- DROP EXISTING TABLES (safe re-run)
-- =============================================================

DROP TABLE IF EXISTS fact_listings;
DROP TABLE IF EXISTS dim_host;
DROP TABLE IF EXISTS dim_location;
DROP TABLE IF EXISTS dim_room;
DROP TABLE IF EXISTS dim_property;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS neighbourhood_aggregates;


-- =============================================================
-- DIMENSION: dim_host
-- One row per unique host
-- Tracks host profile and classification
-- =============================================================

CREATE TABLE dim_host (
    host_key            INTEGER PRIMARY KEY,   -- surrogate key
    host_id             BIGINT  NOT NULL,       -- natural key from source
    host_name           VARCHAR,
    host_since          DATE,
    host_tenure_years   DOUBLE,
    host_is_superhost   BOOLEAN,
    host_response_rate  VARCHAR,
    host_response_time  VARCHAR,
    host_is_commercial  BOOLEAN,               -- TRUE if host has >1 listing
    host_listings_count INTEGER,
    host_identity_verified BOOLEAN
);


-- =============================================================
-- DIMENSION: dim_location
-- One row per unique neighbourhood
-- Enables spatial and geographic analysis
-- =============================================================

CREATE TABLE dim_location (
    location_key                    INTEGER PRIMARY KEY,  -- surrogate key
    neighbourhood_cleansed          VARCHAR NOT NULL,     -- natural key
    neighbourhood_group_cleansed    VARCHAR,
    latitude                        DOUBLE,
    longitude                       DOUBLE,
    -- Neighbourhood aggregates (denormalized for query performance)
    listing_density                 INTEGER,
    median_price_neighbourhood      DOUBLE,
    avg_price_neighbourhood         DOUBLE,
    avg_review_score_neighbourhood  DOUBLE,
    avg_occupancy_neighbourhood     DOUBLE,
    pct_entire_home_neighbourhood   DOUBLE
);


-- =============================================================
-- DIMENSION: dim_room
-- One row per room type category
-- =============================================================

CREATE TABLE dim_room (
    room_key        INTEGER PRIMARY KEY,  -- surrogate key
    room_type       VARCHAR NOT NULL,     -- natural key
    room_category   VARCHAR               -- broad grouping
);

-- Insert standard room types
INSERT INTO dim_room VALUES
    (1, 'Entire Home/Apt',  'Entire Space'),
    (2, 'Private Room',     'Shared Space'),
    (3, 'Shared Room',      'Shared Space'),
    (4, 'Hotel Room',       'Commercial'),
    (5, 'Other',            'Unknown');


-- =============================================================
-- DIMENSION: dim_property
-- One row per property type category
-- =============================================================

CREATE TABLE dim_property (
    property_key    INTEGER PRIMARY KEY,
    property_type   VARCHAR NOT NULL,
    property_group  VARCHAR
);

INSERT INTO dim_property VALUES
    (1,  'Apartment',               'Apartment'),
    (2,  'Private Room - Apartment','Apartment'),
    (3,  'Villa',                   'Villa'),
    (4,  'House',                   'House'),
    (5,  'Private Room - House',    'House'),
    (6,  'Guesthouse',              'Guesthouse'),
    (7,  'Hotel',                   'Hotel'),
    (8,  'Other',                   'Other');


-- =============================================================
-- DIMENSION: dim_date
-- Date dimension for temporal analysis
-- Covers the calendar range of the dataset
-- =============================================================

CREATE TABLE dim_date (
    date_key        INTEGER PRIMARY KEY,  -- YYYYMMDD format
    full_date       DATE    NOT NULL,
    year            INTEGER,
    quarter         INTEGER,
    month           INTEGER,
    month_name      VARCHAR,
    week_of_year    INTEGER,
    day_of_month    INTEGER,
    day_of_week     INTEGER,              -- 0=Mon, 6=Sun
    day_name        VARCHAR,
    is_weekend      BOOLEAN,
    season          VARCHAR               -- Hot/Cool/Rainy (Bangkok)
);

-- Populate dim_date for 2024-01-01 to 2026-12-31
INSERT INTO dim_date
SELECT
    CAST(STRFTIME(gs.d, '%Y%m%d') AS INTEGER)   AS date_key,
    gs.d                                          AS full_date,
    YEAR(gs.d)                                    AS year,
    QUARTER(gs.d)                                 AS quarter,
    MONTH(gs.d)                                   AS month,
    STRFTIME(gs.d, '%B')                          AS month_name,
    WEEKOFYEAR(gs.d)                              AS week_of_year,
    DAY(gs.d)                                     AS day_of_month,
    DAYOFWEEK(gs.d)                               AS day_of_week,
    DAYNAME(gs.d)                                 AS day_name,
    DAYOFWEEK(gs.d) IN (0, 6)                     AS is_weekend,
    CASE
        WHEN MONTH(gs.d) IN (3, 4, 5)   THEN 'Hot Season'
        WHEN MONTH(gs.d) IN (6,7,8,9,10) THEN 'Rainy Season'
        ELSE                                  'Cool Season'
    END                                           AS season
FROM (
    SELECT UNNEST(
        GENERATE_SERIES(
            DATE '2024-01-01',
            DATE '2026-12-31',
            INTERVAL '1 day'
        )
    ) AS d
) gs;


-- =============================================================
-- FACT TABLE: fact_listings
-- One row per listing (snapshot grain)
-- All foreign keys reference dimension tables
-- Stores all measurable metrics
-- =============================================================

CREATE TABLE fact_listings (

    -- Surrogate key
    listing_key                 INTEGER PRIMARY KEY,

    -- Natural key
    listing_id                  BIGINT  NOT NULL,

    -- Foreign keys → dimensions
    host_key                    INTEGER REFERENCES dim_host(host_key),
    location_key                INTEGER REFERENCES dim_location(location_key),
    room_key                    INTEGER REFERENCES dim_room(room_key),
    property_key                INTEGER REFERENCES dim_property(property_key),
    last_scraped_date_key       INTEGER REFERENCES dim_date(date_key),

    -- Listing attributes
    listing_name                VARCHAR,
    listing_url                 VARCHAR,
    description                 VARCHAR,
    accommodates                INTEGER,
    bedrooms                    INTEGER,
    beds                        INTEGER,
    bathrooms                   DOUBLE,
    amenities                   VARCHAR,
    minimum_nights              INTEGER,
    maximum_nights              INTEGER,

    -- ── Pricing measures ──
    price                       DOUBLE,
    price_per_bedroom           DOUBLE,
    price_vs_neighbourhood_pct  DOUBLE,   -- premium/discount vs neighbourhood
    avg_price_calendar          DOUBLE,   -- from calendar aggregation
    avg_price_weekend           DOUBLE,
    avg_price_weekday           DOUBLE,
    weekend_price_premium_pct   DOUBLE,

    -- ── Availability measures ──
    availability_30             INTEGER,
    availability_60             INTEGER,
    availability_90             INTEGER,
    availability_365            INTEGER,
    occupancy_rate              DOUBLE,   -- from calendar (booked/total days)
    peak_price_month            INTEGER,  -- month number with highest avg price

    -- ── Review measures ──
    number_of_reviews           INTEGER,
    number_of_reviews_ltm       INTEGER,  -- last 12 months
    review_scores_rating        DOUBLE,
    review_scores_accuracy      DOUBLE,
    review_scores_cleanliness   DOUBLE,
    review_scores_checkin       DOUBLE,
    review_scores_communication DOUBLE,
    review_scores_location      DOUBLE,
    review_scores_value         DOUBLE,
    reviews_per_month           DOUBLE,
    review_frequency            DOUBLE,   -- derived: reviews per month

    -- ── Revenue measures ──
    estimated_annual_revenue    DOUBLE,
    revenue_per_available_day   DOUBLE,

    -- ── Host measures ──
    host_tenure_years           DOUBLE,
    host_is_commercial          BOOLEAN,

    -- ── Record quality flags ──
    record_valid                BOOLEAN,
    price_flag                  VARCHAR,
    geo_valid                   BOOLEAN
);


-- =============================================================
-- NEIGHBOURHOOD AGGREGATES TABLE
-- (Not a dimension — a pre-aggregated summary table
--  for fast neighbourhood-level queries)
-- =============================================================

CREATE TABLE neighbourhood_aggregates (
    neighbourhood_name              VARCHAR PRIMARY KEY,
    listing_density                 INTEGER,
    median_price_neighbourhood      DOUBLE,
    avg_price_neighbourhood         DOUBLE,
    avg_review_score_neighbourhood  DOUBLE,
    avg_occupancy_neighbourhood     DOUBLE,
    pct_entire_home_neighbourhood   DOUBLE
);