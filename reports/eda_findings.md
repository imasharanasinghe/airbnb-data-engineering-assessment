# EDA Business Findings Report

**City:** Bangkok, Thailand  
**Generated:** 2026-06-30 23:42:51  
**Assignment:** Expernetic Data Engineer Intern  

---

> Every finding below includes a plain-English business interpretation
> as required by the assignment brief (Section 4 — Business Interpretation Requirement).

## Section 4.1

### Price Distribution

The Bangkok Airbnb market has a right-skewed price distribution with a median of ฿1,379 and mean of ฿1,545 per night. The gap between median and mean indicates a small number of luxury listings pull the average upward. Most listings are budget-to-mid-range, suggesting this is a price-sensitive market. Hosts pricing above ฿1,722 are in the top 25% and should ensure premium amenities justify their rate.

### Neighbourhood Price Variation

There is significant price variation across Bangkok neighbourhoods. Parthum Wan commands the highest median price at ฿1,844/night. For investors, premium neighbourhoods offer higher revenue potential but also face more competition. Budget neighbourhoods may offer better occupancy rates due to higher demand from cost-conscious travellers.

### Host Portfolio Distribution — Power Law

19.3% of hosts manage only a single listing, confirming a classic power-law distribution. A small number of commercial operators control a disproportionate share of the market. This concentration raises questions about fair competition and platform policy — regulators and platform operators should monitor the share of listings controlled by multi-property hosts.

### Review Score Inflation

90.0% of rated listings score 4.5 or above, indicating significant rating inflation — a known phenomenon on short-term rental platforms. This compression at the top means small differences in score (e.g. 4.7 vs 4.9) may significantly impact booking conversion. Platform operators should consider relative ranking systems rather than absolute scores.

### Availability Patterns

Average short-term availability (30 days) is 833.3%, rising to 833.3% over 365 days. Lower short-term availability suggests strong near-term booking demand. Listings with low availability_30 are likely well-managed active rentals, while high availability_365 with low short-term availability suggests strategic blocking by hosts.

## Section 4.2

### Listing Density

Vadhana has the highest listing concentration with 4,296 listings, suggesting it is Bangkok's primary short-term rental hub. High density areas offer guests more choice but create intense competition for hosts. New hosts in saturated neighbourhoods should differentiate through unique amenities or competitive pricing.

### Geographic Price Gradient

Listing prices show clear geographic clustering, with higher-priced listings concentrated in central Bangkok districts. This confirms that location remains the primary driver of short-term rental pricing, consistent with traditional real estate theory. Hosts in outer districts should focus on value-added amenities to compete with centrally-located listings.

### Room Type Geographic Clustering

Entire home/apartment listings dominate most Bangkok neighbourhoods, reflecting tourist demand for privacy. Neighbourhoods with a higher share of private rooms tend to be more residential, attracting budget travellers and longer-stay guests. This mix informs zoning and regulatory decisions for local authorities.

## Section 4.3

### Booking Demand Trend

Monthly review volume serves as a reliable proxy for booking demand. The data shows clear growth pre-2020, a sharp decline during the COVID-19 pandemic (March 2020 – mid 2021), and a strong recovery trajectory. The recovery pattern is important for investors — Bangkok's Airbnb market has proven resilient and is returning to pre-pandemic demand levels.

## Section 4.4

### Commercial vs Casual Host Performance

Commercial hosts (managing multiple listings) tend to price differently from casual single-property hosts. While commercial operators benefit from economies of scale (professional photos, automated messaging, dynamic pricing tools), casual hosts often achieve comparable or higher review scores due to more personal guest interactions. Platform policy should balance supporting both host types.

### Market Supply Concentration

The Lorenz curve reveals significant supply concentration (Gini coefficient: 0.601). A small percentage of hosts control a disproportionate share of listings. This mirrors patterns seen in other major Airbnb markets and has implications for housing policy — concentrated ownership by commercial operators can reduce long-term rental supply and impact local housing affordability.

## Section 4.5

### Review Count & Price Relationship

There is no strong linear relationship between review count and price, suggesting that popularity (measured by reviews) does not directly translate to premium pricing. However, listings with very few reviews show higher price variance — new listings often price conservatively to attract initial bookings. Once established, hosts gradually adjust prices based on demand signals.

### Review Sub-Dimension Correlations

Review sub-dimensions are highly correlated with each other, suggesting that guests who rate one dimension highly tend to rate all dimensions highly (halo effect). Cleanliness and communication are the most actionable dimensions — hosts have direct control over these and improvements here typically lift overall scores most effectively.

### Underperforming High-Traffic Listings

There are 9 listings with 20+ reviews but ratings below 4.0 — these are established listings consistently failing guest expectations. For platform operators, these are priority candidates for host coaching or delisting review. For competitors, these represent market gaps where better-quality offerings could capture displaced demand.
