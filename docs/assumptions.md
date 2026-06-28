# Assumptions & Decisions Log

**Project:** Expernetic Airbnb Data Engineering Assessment  
**City:** Bangkok, Thailand  
**Author:** Imasha Ranasinghe  

---

## Dataset Assumptions

| # | Field | Assumption | Rationale |
|---|-------|-----------|-----------|
| 1 | `price` | Dollar sign ($) prefix means THB in Bangkok context | Inside Airbnb uses $ symbol regardless of local currency |
| 2 | `available = f` in calendar | Treated as booked (occupied) | Standard Inside Airbnb methodology |
| 3 | `reviews_per_month` | Used as booking demand proxy | Direct booking data not available |
| 4 | Coordinates | Bangkok bounds: lat 13.0–14.5, lon 100.0–101.5 | Verified against Bangkok geographic bounds |
| 5 | `minimum_nights > 365` | Treated as data entry error, flagged | No Airbnb listing logically requires >365 min nights |
| 6 | `price = 0` | Invalid — flagged as INVALID_PRICE | A listing at ฿0 is not a real booking price |
| 7 | `host_listings_count > 1` | Classified as commercial host | Standard academic definition for multi-listing operators |
| 8 | Occupancy rate | Upper bound estimate — hosts may block dates without bookings | Known limitation of Inside Airbnb methodology |

---

## Scope Decisions

| Decision | Choice | Reason |
|----------|--------|--------|
| City count | 1 city (Bangkok) | Focused on depth over breadth per assignment philosophy |
| Optional sections | Skipped ML, LLM, Open Innovation | Time constraints; mandatory sections completed with depth |
| Star schema engine | DuckDB | Lightweight, no server setup, excellent SQL support, ideal for local analytics |
| Price outlier cap | ฿50,000 | Captures luxury segment without including obvious data errors |

---

*See `docs/decision_log.md` for engineering-specific decisions.*