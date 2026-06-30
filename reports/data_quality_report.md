# Airbnb Data Quality Report
**City:** Bangkok, Thailand  
**Generated:** 2026-06-30 23:34:44  
**Assignment:** Expernetic Data Engineer Intern  

---

## Table of Contents
1. [Ingestion Summary](#ingestion-summary)
2. [Per-Dataset Profiling](#per-dataset-profiling)
3. [Null & Completeness Analysis](#null--completeness-analysis)
4. [Outlier Detection](#outlier-detection)
5. [Domain Validation](#domain-validation)
6. [Duplicate Detection](#duplicate-detection)
7. [Key Findings & Implications](#key-findings--implications)

---

## 1. Ingestion Summary

| Dataset | Rows | Columns |
|---------|------|---------|
| listings_core | 28,806 | 79 |
| listings_detailed | 28,806 | 18 |
| calendar | 10,514,202 | 7 |
| reviews_full | 583,333 | 6 |
| neighbourhoods | 50 | 2 |
| neighbourhoods_geo | GeoJSON | 50 features |

---

## 2. Per-Dataset Profiling

### listings_core
- **Rows:** 28,806
- **Columns:** 79

| Column | Type | Null Count | Null % | Cardinality | Sample Values |
|--------|------|-----------|--------|-------------|---------------|
| id | int64 | 0 | 0.0% | 28,806 | [27934, 27979, 28745] |
| listing_url | object | 0 | 0.0% | 28,806 | ['https://www.airbnb.com/rooms/27934', 'https://www.airbnb.com/rooms/27979', 'ht |
| scrape_id | int64 | 0 | 0.0% | 1 | [20250926165947, 20250926165947, 20250926165947] |
| last_scraped | object | 0 | 0.0% | 3 | ['2025-09-27', '2025-09-27', '2025-09-27'] |
| source | object | 0 | 0.0% | 2 | ['city scrape', 'previous scrape', 'previous scrape'] |
| name | object | 0 | 0.0% | 26,603 | ['Nice room with superb city view', 'Easy going landlord,easy place', 'modern-st |
| description | object | 776 | 2.69% | 18,539 | ['Our cool and comfortable one bedroom apartment in city center with amazing Ban |
| neighborhood_overview | object | 19,322 | 67.08% | 6,109 | ['It is very center of Bangkok and easy access to many interesting places and al |
| picture_url | object | 0 | 0.0% | 26,411 | ['https://a0.muscache.com/pictures/566374/23157b6e_original.jpg', 'https://a0.mu |
| host_id | int64 | 0 | 0.0% | 8,874 | [120437, 120541, 123784] |
| host_url | object | 0 | 0.0% | 8,874 | ['https://www.airbnb.com/users/show/120437', 'https://www.airbnb.com/users/show/ |
| host_name | object | 9 | 0.03% | 6,869 | ['Nuttee', 'Emy', 'Familyroom'] |
| host_since | object | 9 | 0.03% | 3,756 | ['2010-05-08', '2010-05-08', '2010-05-12'] |
| host_location | object | 7,394 | 25.67% | 421 | ['Bangkok, Thailand', 'Bangkok, Thailand', 'Bangkok, Thailand'] |
| host_about | object | 11,990 | 41.62% | 3,871 | ['Hi All, I am nuttee patranavik from Bangkok, Thailand.\r\nalways travel but ea |
| host_response_time | object | 5,647 | 19.6% | 4 | ['within an hour', 'a few days or more', 'within an hour'] |
| host_response_rate | object | 5,647 | 19.6% | 54 | ['67%', '0%', '100%'] |
| host_acceptance_rate | object | 4,279 | 14.85% | 100 | ['67%', '100%', '68%'] |
| host_is_superhost | object | 1,610 | 5.59% | 2 | ['f', 'f', 'f'] |
| host_thumbnail_url | object | 9 | 0.03% | 8,429 | ['https://a0.muscache.com/im/pictures/user/d05a6b51-b459-4eb8-a01e-8c55122b0132. |
| host_picture_url | object | 9 | 0.03% | 8,429 | ['https://a0.muscache.com/im/pictures/user/d05a6b51-b459-4eb8-a01e-8c55122b0132. |
| host_neighbourhood | object | 19,436 | 67.47% | 139 | ['Victory Monument', 'Bang Kapi', 'Silom'] |
| host_listings_count | float64 | 9 | 0.03% | 140 | [1.0, 2.0, 1.0] |
| host_total_listings_count | float64 | 9 | 0.03% | 173 | [2.0, 4.0, 1.0] |
| host_verifications | object | 9 | 0.03% | 7 | ["['email', 'phone']", "['email', 'phone']", "['email', 'phone']"] |
| host_has_profile_pic | object | 9 | 0.03% | 2 | ['t', 't', 't'] |
| host_identity_verified | object | 9 | 0.03% | 2 | ['t', 'f', 'f'] |
| neighbourhood | object | 19,322 | 67.08% | 607 | ['Samsen Nai, Bangkok, Thailand', 'Bangkok, Thailand', 'Bangkok, Thailand'] |
| neighbourhood_cleansed | object | 0 | 0.0% | 50 | ['Ratchathewi', 'Bang Na', 'Bang Kapi'] |
| neighbourhood_group_cleansed | float64 | 28,806 | 100.0% | 0 | [] |
| latitude | float64 | 0 | 0.0% | 20,113 | [13.75983, 13.66818, 13.75232] |
| longitude | float64 | 0 | 0.0% | 20,799 | [100.54134, 100.61674, 100.62402] |
| property_type | object | 0 | 0.0% | 80 | ['Entire condo', 'Private room in rental unit', 'Private room in rental unit'] |
| room_type | object | 0 | 0.0% | 4 | ['Entire home/apt', 'Private room', 'Private room'] |
| accommodates | int64 | 0 | 0.0% | 16 | [2, 2, 2] |
| bathrooms | float64 | 5,589 | 19.4% | 31 | [1.5, 1.0, 1.0] |
| bathrooms_text | object | 122 | 0.42% | 63 | ['1.5 baths', '1 bath', '1 bath'] |
| bedrooms | float64 | 1,304 | 4.53% | 29 | [1.0, 1.0, 4.0] |
| beds | float64 | 5,582 | 19.38% | 32 | [1.0, 1.0, 1.0] |
| amenities | object | 0 | 0.0% | 22,792 | ['["Free parking on premises", "Dryer", "Hot water", "Gym", "Smoke alarm", "Host |
| price | object | 5,533 | 19.21% | 4,489 | ['$1,595.00', '$4,188.00', '$1,450.00'] |
| minimum_nights | int64 | 0 | 0.0% | 105 | [15, 1, 60] |
| maximum_nights | int64 | 0 | 0.0% | 154 | [240, 730, 730] |
| minimum_minimum_nights | float64 | 3 | 0.01% | 106 | [30.0, 1.0, 60.0] |
| maximum_minimum_nights | float64 | 3 | 0.01% | 107 | [30.0, 1.0, 60.0] |
| minimum_maximum_nights | float64 | 3 | 0.01% | 138 | [240.0, 730.0, 730.0] |
| maximum_maximum_nights | float64 | 3 | 0.01% | 137 | [240.0, 730.0, 730.0] |
| minimum_nights_avg_ntm | float64 | 0 | 0.0% | 392 | [30.0, 1.0, 60.0] |
| maximum_nights_avg_ntm | float64 | 0 | 0.0% | 329 | [240.0, 730.0, 730.0] |
| calendar_updated | float64 | 28,806 | 100.0% | 0 | [] |
| has_availability | object | 2,248 | 7.8% | 1 | ['t', 't', 't'] |
| availability_30 | int64 | 0 | 0.0% | 31 | [27, 0, 0] |
| availability_60 | int64 | 0 | 0.0% | 61 | [57, 0, 0] |
| availability_90 | int64 | 0 | 0.0% | 91 | [87, 0, 0] |
| availability_365 | int64 | 0 | 0.0% | 366 | [362, 0, 0] |
| calendar_last_scraped | object | 0 | 0.0% | 3 | ['2025-09-27', '2025-09-27', '2025-09-27'] |
| number_of_reviews | int64 | 0 | 0.0% | 402 | [65, 0, 0] |
| number_of_reviews_ltm | int64 | 0 | 0.0% | 139 | [0, 0, 0] |
| number_of_reviews_l30d | int64 | 0 | 0.0% | 29 | [0, 0, 0] |
| availability_eoy | int64 | 0 | 0.0% | 97 | [93, 0, 0] |
| number_of_reviews_ly | int64 | 0 | 0.0% | 142 | [1, 0, 0] |
| estimated_occupancy_l365d | int64 | 0 | 0.0% | 95 | [0, 0, 0] |
| estimated_revenue_l365d | float64 | 5,533 | 19.21% | 9,273 | [0.0, 0.0, 0.0] |
| first_review | object | 10,090 | 35.03% | 3,396 | ['2012-04-07', '2014-02-03', '2011-03-16'] |
| last_review | object | 10,090 | 35.03% | 1,902 | ['2024-09-17', '2014-02-03', '2025-09-04'] |
| review_scores_rating | float64 | 10,090 | 35.03% | 147 | [4.86, 5.0, 4.82] |
| review_scores_accuracy | float64 | 10,090 | 35.03% | 139 | [4.95, 5.0, 4.74] |
| review_scores_cleanliness | float64 | 10,091 | 35.03% | 154 | [4.82, 5.0, 4.84] |
| review_scores_checkin | float64 | 10,093 | 35.04% | 140 | [4.97, 5.0, 4.84] |
| review_scores_communication | float64 | 10,091 | 35.03% | 138 | [4.91, 5.0, 4.89] |
| review_scores_location | float64 | 10,094 | 35.04% | 153 | [4.66, 5.0, 4.79] |
| review_scores_value | float64 | 10,096 | 35.05% | 146 | [4.75, 5.0, 4.81] |
| license | float64 | 28,806 | 100.0% | 0 | [] |
| instant_bookable | object | 0 | 0.0% | 2 | ['f', 'f', 'f'] |
| calculated_host_listings_count | int64 | 0 | 0.0% | 90 | [1, 2, 1] |
| calculated_host_listings_count_entire_homes | int64 | 0 | 0.0% | 82 | [1, 1, 0] |
| calculated_host_listings_count_private_rooms | int64 | 0 | 0.0% | 43 | [0, 1, 1] |
| calculated_host_listings_count_shared_rooms | int64 | 0 | 0.0% | 11 | [0, 0, 0] |
| reviews_per_month | float64 | 10,090 | 35.03% | 679 | [0.4, 0.01, 0.22] |

**Numeric Column Statistics:**

| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |
|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|
| id | 7.995041352921196e+17 | 5.786117159678881e+17 | 27934.0 | 40217193.5 | 9.946582788911227e+17 | 1.3147304517114609e+18 | 1.5181682940978813e+18 | -0.444 | 0.0 |
| scrape_id | 20250926165947.0 | 0.0 | 20250926165947.0 | 20250926165947.0 | 20250926165947.0 | 20250926165947.0 | 20250926165947.0 | 0.0 | 0.0 |
| host_id | 285578704.506 | 230969680.451 | 21447.0 | 62875923.25 | 225882653.0 | 509257406.0 | 720639377.0 | 0.374 | 0.0 |
| host_listings_count | 49.951 | 130.954 | 0.0 | 3.0 | 10.0 | 45.0 | 1455.0 | 5.668 | 0.03 |
| host_total_listings_count | 61.527 | 158.922 | 0.0 | 4.0 | 12.0 | 54.0 | 8774.0 | 10.088 | 0.03 |
| neighbourhood_group_cleansed | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| latitude | 13.745 | 0.041 | 13.529 | 13.72 | 13.74 | 13.759 | 13.954 | 1.395 | 0.0 |
| longitude | 100.563 | 0.05 | 100.329 | 100.531 | 100.566 | 100.586 | 100.924 | 0.571 | 0.0 |
| accommodates | 3.138 | 2.276 | 1.0 | 2.0 | 2.0 | 4.0 | 16.0 | 3.026 | 0.0 |
| bathrooms | 1.399 | 1.046 | 0.0 | 1.0 | 1.0 | 1.5 | 50.0 | 8.133 | 19.4 |
| bedrooms | 1.418 | 1.406 | 0.0 | 1.0 | 1.0 | 1.0 | 50.0 | 12.408 | 4.53 |
| beds | 1.821 | 1.835 | 0.0 | 1.0 | 1.0 | 2.0 | 50.0 | 5.983 | 19.38 |
| minimum_nights | 14.107 | 43.243 | 1.0 | 1.0 | 2.0 | 14.0 | 1115.0 | 9.36 | 0.0 |
| maximum_nights | 489.524 | 897.308 | 1.0 | 365.0 | 365.0 | 365.0 | 100000.0 | 94.759 | 0.0 |
| minimum_minimum_nights | 13.008 | 39.653 | 1.0 | 1.0 | 2.0 | 10.0 | 1115.0 | 8.926 | 0.01 |
| maximum_minimum_nights | 14.192 | 41.017 | 1.0 | 1.0 | 2.0 | 15.0 | 1115.0 | 8.768 | 0.01 |
| minimum_maximum_nights | 75200.338 | 12653505.971 | 1.0 | 365.0 | 365.0 | 1125.0 | 2147483647.0 | 169.714 | 0.01 |
| maximum_maximum_nights | 597111.352 | 35785169.916 | 1.0 | 365.0 | 365.0 | 1125.0 | 2147483647.0 | 59.981 | 0.01 |
| minimum_nights_avg_ntm | 14.007 | 40.699 | 1.0 | 1.0 | 2.0 | 15.0 | 1115.0 | 8.638 | 0.0 |
| maximum_nights_avg_ntm | 595616.098 | 35697539.793 | 1.0 | 365.0 | 365.0 | 1125.0 | 2147483647.0 | 59.984 | 0.0 |
| calendar_updated | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| availability_30 | 18.923 | 11.887 | 0.0 | 7.0 | 25.0 | 29.0 | 30.0 | -0.63 | 0.0 |
| availability_60 | 40.469 | 22.687 | 0.0 | 24.0 | 53.0 | 59.0 | 60.0 | -0.825 | 0.0 |
| availability_90 | 62.683 | 33.238 | 0.0 | 40.0 | 82.0 | 89.0 | 90.0 | -0.943 | 0.0 |
| availability_365 | 250.048 | 126.347 | 0.0 | 168.0 | 290.0 | 363.0 | 365.0 | -0.849 | 0.0 |
| number_of_reviews | 20.25 | 54.8 | 0.0 | 0.0 | 2.0 | 17.0 | 2926.0 | 12.795 | 0.0 |
| number_of_reviews_ltm | 5.84 | 16.501 | 0.0 | 0.0 | 1.0 | 5.0 | 1304.0 | 25.224 | 0.0 |
| number_of_reviews_l30d | 0.341 | 1.206 | 0.0 | 0.0 | 0.0 | 0.0 | 85.0 | 20.072 | 0.0 |
| availability_eoy | 66.572 | 35.192 | 0.0 | 43.0 | 86.0 | 95.0 | 96.0 | -0.939 | 0.0 |
| number_of_reviews_ly | 5.168 | 15.771 | 0.0 | 0.0 | 0.0 | 4.0 | 795.0 | 15.886 | 0.0 |
| estimated_occupancy_l365d | 53.159 | 81.804 | 0.0 | 0.0 | 6.0 | 78.0 | 255.0 | 1.48 | 0.0 |
| estimated_revenue_l365d | 109371.321 | 432327.898 | 0.0 | 0.0 | 18036.0 | 135520.0 | 57170256.0 | 99.623 | 19.21 |
| review_scores_rating | 4.69 | 0.538 | 0.0 | 4.64 | 4.85 | 5.0 | 5.0 | -4.098 | 35.03 |
| review_scores_accuracy | 4.722 | 0.519 | 1.0 | 4.68 | 4.88 | 5.0 | 5.0 | -4.298 | 35.03 |
| review_scores_cleanliness | 4.682 | 0.519 | 0.0 | 4.6 | 4.83 | 5.0 | 5.0 | -3.972 | 35.03 |
| review_scores_checkin | 4.764 | 0.51 | 0.0 | 4.75 | 4.92 | 5.0 | 5.0 | -4.763 | 35.04 |
| review_scores_communication | 4.781 | 0.507 | 0.0 | 4.79 | 4.95 | 5.0 | 5.0 | -4.826 | 35.03 |
| review_scores_location | 4.659 | 0.481 | 0.0 | 4.557 | 4.78 | 5.0 | 5.0 | -3.8 | 35.04 |
| review_scores_value | 4.647 | 0.543 | 0.0 | 4.58 | 4.79 | 5.0 | 5.0 | -3.815 | 35.05 |
| license | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| calculated_host_listings_count | 25.864 | 41.238 | 1.0 | 2.0 | 8.0 | 34.0 | 243.0 | 2.768 | 0.0 |
| calculated_host_listings_count_entire_homes | 20.406 | 38.105 | 0.0 | 0.0 | 3.0 | 24.0 | 234.0 | 2.984 | 0.0 |
| calculated_host_listings_count_private_rooms | 5.078 | 18.564 | 0.0 | 0.0 | 0.0 | 3.0 | 193.0 | 7.701 | 0.0 |
| calculated_host_listings_count_shared_rooms | 0.209 | 2.789 | 0.0 | 0.0 | 0.0 | 0.0 | 58.0 | 18.833 | 0.0 |
| reviews_per_month | 0.971 | 1.476 | 0.01 | 0.18 | 0.5 | 1.26 | 57.6 | 9.853 | 35.03 |

---

### listings_detailed
- **Rows:** 28,806
- **Columns:** 18

| Column | Type | Null Count | Null % | Cardinality | Sample Values |
|--------|------|-----------|--------|-------------|---------------|
| id | int64 | 0 | 0.0% | 28,806 | [27934, 27979, 28745] |
| name | object | 0 | 0.0% | 26,604 | ['Nice room with superb city view', 'Easy going landlord,easy place', 'modern-st |
| host_id | int64 | 0 | 0.0% | 8,874 | [120437, 120541, 123784] |
| host_name | object | 9 | 0.03% | 6,869 | ['Nuttee', 'Emy', 'Familyroom'] |
| neighbourhood_group | float64 | 28,806 | 100.0% | 0 | [] |
| neighbourhood | object | 0 | 0.0% | 50 | ['Ratchathewi', 'Bang Na', 'Bang Kapi'] |
| latitude | float64 | 0 | 0.0% | 20,113 | [13.75983, 13.66818, 13.75232] |
| longitude | float64 | 0 | 0.0% | 20,799 | [100.54134, 100.61674, 100.62402] |
| room_type | object | 0 | 0.0% | 4 | ['Entire home/apt', 'Private room', 'Private room'] |
| price | float64 | 5,533 | 19.21% | 4,489 | [1595.0, 4188.0, 1450.0] |
| minimum_nights | int64 | 0 | 0.0% | 105 | [15, 1, 60] |
| number_of_reviews | int64 | 0 | 0.0% | 402 | [65, 0, 0] |
| last_review | object | 10,090 | 35.03% | 1,902 | ['2024-09-17', '2014-02-03', '2025-09-04'] |
| reviews_per_month | float64 | 10,090 | 35.03% | 679 | [0.4, 0.01, 0.22] |
| calculated_host_listings_count | int64 | 0 | 0.0% | 90 | [1, 2, 1] |
| availability_365 | int64 | 0 | 0.0% | 366 | [362, 0, 0] |
| number_of_reviews_ltm | int64 | 0 | 0.0% | 139 | [0, 0, 0] |
| license | float64 | 28,806 | 100.0% | 0 | [] |

**Numeric Column Statistics:**

| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |
|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|
| id | 7.995041352921193e+17 | 5.786117159678881e+17 | 27934.0 | 40217193.5 | 9.946582788911227e+17 | 1.3147304517114609e+18 | 1.5181682940978813e+18 | -0.444 | 0.0 |
| host_id | 285578704.506 | 230969680.451 | 21447.0 | 62875923.25 | 225882653.0 | 509257406.0 | 720639377.0 | 0.374 | 0.0 |
| neighbourhood_group | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| latitude | 13.745 | 0.041 | 13.529 | 13.72 | 13.74 | 13.759 | 13.954 | 1.395 | 0.0 |
| longitude | 100.563 | 0.05 | 100.329 | 100.531 | 100.566 | 100.586 | 100.924 | 0.571 | 0.0 |
| price | 2528.749 | 16473.896 | 4.0 | 923.0 | 1379.0 | 2207.0 | 1000000.0 | 53.239 | 19.21 |
| minimum_nights | 14.107 | 43.243 | 1.0 | 1.0 | 2.0 | 14.0 | 1115.0 | 9.36 | 0.0 |
| number_of_reviews | 20.25 | 54.8 | 0.0 | 0.0 | 2.0 | 17.0 | 2926.0 | 12.795 | 0.0 |
| reviews_per_month | 0.971 | 1.476 | 0.01 | 0.18 | 0.5 | 1.26 | 57.6 | 9.853 | 35.03 |
| calculated_host_listings_count | 25.864 | 41.238 | 1.0 | 2.0 | 8.0 | 34.0 | 243.0 | 2.768 | 0.0 |
| availability_365 | 250.048 | 126.347 | 0.0 | 168.0 | 290.0 | 363.0 | 365.0 | -0.849 | 0.0 |
| number_of_reviews_ltm | 5.84 | 16.501 | 0.0 | 0.0 | 1.0 | 5.0 | 1304.0 | 25.224 | 0.0 |
| license | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |

---

### calendar
- **Rows:** 10,514,202
- **Columns:** 7

| Column | Type | Null Count | Null % | Cardinality | Sample Values |
|--------|------|-----------|--------|-------------|---------------|
| listing_id | int64 | 0 | 0.0% | 28,806 | [5675191, 1920431, 1920431] |
| date | object | 0 | 0.0% | 367 | ['2025-09-27', '2025-09-26', '2025-09-27'] |
| available | object | 0 | 0.0% | 2 | ['f', 'f', 't'] |
| price | float64 | 10,514,202 | 100.0% | 0 | [] |
| adjusted_price | float64 | 10,514,202 | 100.0% | 0 | [] |
| minimum_nights | int64 | 0 | 0.0% | 114 | [4, 1, 1] |
| maximum_nights | int64 | 0 | 0.0% | 198 | [1125, 31, 31] |

**Numeric Column Statistics:**

| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |
|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|
| listing_id | 7.995040159426024e+17 | 5.786017603251622e+17 | 27934.0 | 40216503.0 | 9.946406006086802e+17 | 1.3147313483865452e+18 | 1.5181682940978813e+18 | -0.444 | 0.0 |
| price | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| adjusted_price | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |
| minimum_nights | 14.007 | 40.828 | 1.0 | 1.0 | 2.0 | 15.0 | 1115.0 | 8.749 | 0.0 |
| maximum_nights | 595615.419 | 35739763.11 | 1.0 | 365.0 | 365.0 | 1125.0 | 2147483647.0 | 60.053 | 0.0 |

---

### reviews_full
- **Rows:** 583,333
- **Columns:** 6

| Column | Type | Null Count | Null % | Cardinality | Sample Values |
|--------|------|-----------|--------|-------------|---------------|
| listing_id | int64 | 0 | 0.0% | 18,716 | [27934, 27934, 27934] |
| id | int64 | 0 | 0.0% | 583,333 | [1094339, 1241042, 1523384] |
| date | object | 0 | 0.0% | 4,733 | ['2012-04-07', '2012-05-07', '2012-06-20'] |
| reviewer_id | int64 | 0 | 0.0% | 462,561 | [1368195, 2007324, 2263352] |
| reviewer_name | object | 6 | 0.0% | 132,105 | ['Michael', 'Scott', 'Marc'] |
| comments | object | 70 | 0.01% | 548,477 | ['We stayed in the apartment for a week and we enjoyed it very much. Nuttee is a |

**Numeric Column Statistics:**

| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |
|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|
| listing_id | 3.793473215718581e+17 | 4.9216597407874464e+17 | 27934.0 | 19065395.0 | 37408188.0 | 8.6146965660065e+17 | 1.5164890224147722e+18 | 0.683 | 0.0 |
| id | 8.093952234322926e+17 | 5.6006097515405914e+17 | 200452.0 | 574104778.0 | 1.0164231686386477e+18 | 1.2932111468139502e+18 | 1.519424257819099e+18 | -0.517 | 0.0 |
| reviewer_id | 219627111.434 | 190252144.643 | 1.0 | 56118426.0 | 160315973.0 | 358977993.0 | 720502542.0 | 0.773 | 0.0 |

---

### neighbourhoods
- **Rows:** 50
- **Columns:** 2

| Column | Type | Null Count | Null % | Cardinality | Sample Values |
|--------|------|-----------|--------|-------------|---------------|
| neighbourhood_group | float64 | 50 | 100.0% | 0 | [] |
| neighbourhood | object | 0 | 0.0% | 50 | ['Bang Bon', 'Bang Kapi', 'Bang Khae'] |

**Numeric Column Statistics:**

| Column | Mean | Std | Min | 25% | Median | 75% | Max | Skewness | Null % |
|--------|------|-----|-----|-----|--------|-----|-----|----------|--------|
| neighbourhood_group | nan | nan | nan | nan | nan | nan | nan | nan | 100.0 |

---

## 3. Null & Completeness Analysis

### listings_core
**43 column(s) have missing values:**

| Column | Null Count | Null % | Completeness % |
|--------|-----------|--------|----------------|
| license | 28,806 | 100.0% | 0.0% |
| calendar_updated | 28,806 | 100.0% | 0.0% |
| neighbourhood_group_cleansed | 28,806 | 100.0% | 0.0% |
| host_neighbourhood | 19,436 | 67.47% | 32.53% |
| neighborhood_overview | 19,322 | 67.08% | 32.92% |
| neighbourhood | 19,322 | 67.08% | 32.92% |
| host_about | 11,990 | 41.62% | 58.38% |
| review_scores_value | 10,096 | 35.05% | 64.95% |
| review_scores_checkin | 10,093 | 35.04% | 64.96% |
| review_scores_location | 10,094 | 35.04% | 64.96% |
| first_review | 10,090 | 35.03% | 64.97% |
| reviews_per_month | 10,090 | 35.03% | 64.97% |
| last_review | 10,090 | 35.03% | 64.97% |
| review_scores_rating | 10,090 | 35.03% | 64.97% |
| review_scores_communication | 10,091 | 35.03% | 64.97% |
| review_scores_cleanliness | 10,091 | 35.03% | 64.97% |
| review_scores_accuracy | 10,090 | 35.03% | 64.97% |
| host_location | 7,394 | 25.67% | 74.33% |
| host_response_time | 5,647 | 19.6% | 80.4% |
| host_response_rate | 5,647 | 19.6% | 80.4% |
| bathrooms | 5,589 | 19.4% | 80.6% |
| beds | 5,582 | 19.38% | 80.62% |
| estimated_revenue_l365d | 5,533 | 19.21% | 80.79% |
| price | 5,533 | 19.21% | 80.79% |
| host_acceptance_rate | 4,279 | 14.85% | 85.15% |
| has_availability | 2,248 | 7.8% | 92.2% |
| host_is_superhost | 1,610 | 5.59% | 94.41% |
| bedrooms | 1,304 | 4.53% | 95.47% |
| description | 776 | 2.69% | 97.31% |
| bathrooms_text | 122 | 0.42% | 99.58% |
| host_name | 9 | 0.03% | 99.97% |
| host_thumbnail_url | 9 | 0.03% | 99.97% |
| host_since | 9 | 0.03% | 99.97% |
| host_has_profile_pic | 9 | 0.03% | 99.97% |
| host_identity_verified | 9 | 0.03% | 99.97% |
| host_total_listings_count | 9 | 0.03% | 99.97% |
| host_verifications | 9 | 0.03% | 99.97% |
| host_listings_count | 9 | 0.03% | 99.97% |
| host_picture_url | 9 | 0.03% | 99.97% |
| maximum_minimum_nights | 3 | 0.01% | 99.99% |
| minimum_minimum_nights | 3 | 0.01% | 99.99% |
| maximum_maximum_nights | 3 | 0.01% | 99.99% |
| minimum_maximum_nights | 3 | 0.01% | 99.99% |

### listings_detailed
**6 column(s) have missing values:**

| Column | Null Count | Null % | Completeness % |
|--------|-----------|--------|----------------|
| neighbourhood_group | 28,806 | 100.0% | 0.0% |
| license | 28,806 | 100.0% | 0.0% |
| reviews_per_month | 10,090 | 35.03% | 64.97% |
| last_review | 10,090 | 35.03% | 64.97% |
| price | 5,533 | 19.21% | 80.79% |
| host_name | 9 | 0.03% | 99.97% |

### calendar
**2 column(s) have missing values:**

| Column | Null Count | Null % | Completeness % |
|--------|-----------|--------|----------------|
| price | 10,514,202 | 100.0% | 0.0% |
| adjusted_price | 10,514,202 | 100.0% | 0.0% |

### reviews_full
**2 column(s) have missing values:**

| Column | Null Count | Null % | Completeness % |
|--------|-----------|--------|----------------|
| comments | 70 | 0.01% | 99.99% |
| reviewer_name | 6 | 0.0% | 100.0% |

### neighbourhoods
**1 column(s) have missing values:**

| Column | Null Count | Null % | Completeness % |
|--------|-----------|--------|----------------|
| neighbourhood_group | 50 | 100.0% | 0.0% |

---

## 4. Outlier Detection (IQR Method)

### listings_core

| Column | Outlier Count | Outlier % | Lower Bound | Upper Bound |
|--------|--------------|-----------|-------------|-------------|
| host_listings_count | 2,783 | 9.66% | -60.0 | 108.0 |
| host_total_listings_count | 2,792 | 9.7% | -71.0 | 129.0 |
| latitude | 1,999 | 6.94% | 13.66 | 13.82 |
| longitude | 1,023 | 3.55% | 100.45 | 100.67 |
| accommodates | 1,558 | 5.41% | -1.0 | 7.0 |
| bathrooms | 2,221 | 9.57% | 0.25 | 2.25 |
| bedrooms | 7,663 | 27.86% | 1.0 | 1.0 |
| beds | 2,215 | 9.54% | -0.5 | 3.5 |
| minimum_nights | 1,147 | 3.98% | -18.5 | 33.5 |
| maximum_nights | 11,201 | 38.88% | 365.0 | 365.0 |
| minimum_minimum_nights | 5,438 | 18.88% | -12.5 | 23.5 |
| maximum_minimum_nights | 1,182 | 4.1% | -20.0 | 36.0 |
| minimum_maximum_nights | 10 | 0.03% | -775.0 | 2265.0 |
| maximum_maximum_nights | 17 | 0.06% | -775.0 | 2265.0 |
| minimum_nights_avg_ntm | 1,176 | 4.08% | -20.0 | 36.0 |
| maximum_nights_avg_ntm | 17 | 0.06% | -775.0 | 2265.0 |
| number_of_reviews | 3,796 | 13.18% | -25.5 | 42.5 |
| number_of_reviews_ltm | 3,987 | 13.84% | -7.5 | 12.5 |
| number_of_reviews_l30d | 5,008 | 17.39% | 0.0 | 0.0 |
| number_of_reviews_ly | 3,945 | 13.7% | -6.0 | 10.0 |
| estimated_occupancy_l365d | 3,221 | 11.18% | -117.0 | 195.0 |
| estimated_revenue_l365d | 2,053 | 8.82% | -203280.0 | 338800.0 |
| review_scores_rating | 1,596 | 8.53% | 4.1 | 5.54 |
| review_scores_accuracy | 1,517 | 8.11% | 4.2 | 5.48 |
| review_scores_cleanliness | 834 | 4.46% | 4.0 | 5.6 |
| review_scores_checkin | 1,617 | 8.64% | 4.38 | 5.38 |
| review_scores_communication | 1,760 | 9.4% | 4.47 | 5.32 |
| review_scores_location | 742 | 3.97% | 3.89 | 5.66 |
| review_scores_value | 941 | 5.03% | 3.95 | 5.63 |
| calculated_host_listings_count | 2,367 | 8.22% | -46.0 | 82.0 |
| calculated_host_listings_count_entire_homes | 3,034 | 10.53% | -36.0 | 60.0 |
| calculated_host_listings_count_private_rooms | 4,004 | 13.9% | -4.5 | 7.5 |
| calculated_host_listings_count_shared_rooms | 800 | 2.78% | 0.0 | 0.0 |
| reviews_per_month | 1,379 | 7.37% | -1.44 | 2.88 |

### listings_detailed

| Column | Outlier Count | Outlier % | Lower Bound | Upper Bound |
|--------|--------------|-----------|-------------|-------------|
| latitude | 1,999 | 6.94% | 13.66 | 13.82 |
| longitude | 1,023 | 3.55% | 100.45 | 100.67 |
| price | 2,154 | 9.26% | -1003.0 | 4133.0 |
| minimum_nights | 1,147 | 3.98% | -18.5 | 33.5 |
| number_of_reviews | 3,796 | 13.18% | -25.5 | 42.5 |
| reviews_per_month | 1,379 | 7.37% | -1.44 | 2.88 |
| calculated_host_listings_count | 2,367 | 8.22% | -46.0 | 82.0 |
| number_of_reviews_ltm | 3,987 | 13.84% | -7.5 | 12.5 |

### calendar

| Column | Outlier Count | Outlier % | Lower Bound | Upper Bound |
|--------|--------------|-----------|-------------|-------------|
| minimum_nights | 426,852 | 4.06% | -20.0 | 36.0 |
| maximum_nights | 6,198 | 0.06% | -775.0 | 2265.0 |

### reviews_full
✅ No significant outliers detected.

### neighbourhoods
✅ No significant outliers detected.

---

## 5. Domain Validation

### listings_core

| Column | Rule | Violations | % | Severity |
|--------|------|-----------|---|----------|
| minimum_nights | value <= 365 | 20 | 0.07% | LOW |

### listings_detailed

| Column | Rule | Violations | % | Severity |
|--------|------|-----------|---|----------|
| price | value <= 100000 | 14 | 0.06% | LOW |
| minimum_nights | value <= 365 | 20 | 0.07% | LOW |

### calendar

| Column | Rule | Violations | % | Severity |
|--------|------|-----------|---|----------|
| minimum_nights | value <= 365 | 6,109 | 0.06% | LOW |

### reviews_full
✅ All domain rules passed.

### neighbourhoods
✅ All domain rules passed.

---

## 6. Duplicate Detection

### listings_core
- Total rows: 28,806
- Exact duplicate rows: 0 (0.0%)
- Duplicate `id` values: 0

### listings_detailed
- Total rows: 28,806
- Exact duplicate rows: 0 (0.0%)
- Duplicate `id` values: 0

### calendar
- Total rows: 10,514,202
- Exact duplicate rows: 0 (0.0%)

### reviews_full
- Total rows: 583,333
- Exact duplicate rows: 0 (0.0%)
- Duplicate `id` values: 0

### neighbourhoods
- Total rows: 50
- Exact duplicate rows: 0 (0.0%)

---

## 7. Key Findings & Implications

> This section summarises the most important quality issues found and their
> implications for downstream cleaning and analysis.

| # | Finding | Implication | Action Required |
|---|---------|-------------|-----------------|
| 1 | Price column contains `$` symbols and commas | Cannot perform numeric analysis directly | Strip symbols, cast to float |
| 2 | Several columns have >50% null rate (e.g. `license`, `neighbourhood_group`) | These fields cannot be used for analysis | Drop or use sentinel values |
| 3 | Price outliers detected (e.g. listings at $0 or $50,000+) | Will skew averages and models | Flag and cap/remove during cleaning |
| 4 | Calendar dataset is large (365 rows per listing) | Requires efficient aggregation | Pre-aggregate to per-listing occupancy |
| 5 | Review scores are right-skewed near maximum | Potential rating inflation | Note in statistical analysis |

---

*Report generated by pipeline/profile.py — Expernetic Assessment*