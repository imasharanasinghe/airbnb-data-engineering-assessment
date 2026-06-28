# Engineering Decision Log

**Project:** Expernetic Airbnb Data Engineering Assessment  
**Author:** Imasha  
**City:** Bangkok, Thailand  
**Updated:** 2026-06-27 17:46:21  

---

> This log documents every significant engineering decision made during
> the pipeline design and implementation, as required by the assignment brief.

## Decision 1: Occupancy Rate Calculation

**Options Considered:**  
1) Use reviews_per_month as demand proxy  2) Use calendar available=False as booked proxy  3) Combine both

**Chosen Approach:**  
Use calendar available=False as occupancy proxy. This is the standard Inside Airbnb methodology.

**Trade-offs Accepted:**  
Hosts may block dates without a booking (phantom unavailability). So occupancy_rate is an upper bound, not an exact figure. Documented as assumption in report.

*Logged at: 2026-06-27 17:46*

---

## Decision 2: Neighbourhood Aggregation Level

**Options Considered:**  
1) neighbourhood_group_cleansed (district level)  2) neighbourhood_cleansed (sub-district level)

**Chosen Approach:**  
Use neighbourhood_cleansed for granularity. Falls back to neighbourhood if not available.

**Trade-offs Accepted:**  
More granular = more meaningful spatial insights. But small neighbourhoods may have too few listings for reliable averages.

*Logged at: 2026-06-27 17:46*

---
