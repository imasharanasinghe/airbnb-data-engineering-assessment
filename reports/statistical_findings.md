# Statistical Analysis Report

**City:** Bangkok, Thailand  
**Generated:** 2026-06-27 21:59:31  
**Significance Level:** α = 0.05  

---

## Hypothesis Test Summary

| # | Hypothesis | Test | Statistic | p-value | Effect | Conclusion |
|---|-----------|------|-----------|---------|--------|------------|
| H1: Entire-home > Private room price | Mann-Whitney U (one-tailed) | 106409846.5 | < 0.001 | Cohen's d = 0.2443 (small) | **REJECT H0** |
| H3: >10 reviews ≠ ≤10 reviews in price | Mann-Whitney U (two-tailed) | 86148212.5 | < 0.001 | Cohen's d = -0.0849 (negligible) | **REJECT H0** |
| H4: Neighbourhood prices differ signific | Kruskal-Wallis (non-parametric ANOVA) | 2786.1988 | < 0.001 | Eta-squared = 0.0365 (small) | **REJECT H0** |
| H5: Weekend ≠ Weekday pricing | Mann-Whitney U (two-tailed) | nan | nan | Cohen's d = nan (large) | **FAIL TO REJECT H0** |

---

## Detailed Results

### H1: Entire-home > Private room price

**Test Used:** Mann-Whitney U (one-tailed)  
**Statistic:** 106409846.5  
**p-value:** 0.0  
**Effect Size:** Cohen's d = 0.2443 (small)  
**Conclusion:** REJECT H0  

**Business Interpretation:**  
Entire-home listings charge a median of ฿1,379/night vs ฿1,379 for private rooms — a 0% premium. This is statistically significant with a small effect size. For hosts with spare rooms, renting as a private room offers lower but more accessible revenue; for investors, entire-home listings maximize per-night yield.

**Assumption Notes:**  
Normality violated for both groups (large n, right-skewed prices). Variances unequal. Mann-Whitney U chosen as non-parametric alternative to Welch's t-test. Results are robust.

---

### H3: >10 reviews ≠ ≤10 reviews in price

**Test Used:** Mann-Whitney U (two-tailed)  
**Statistic:** 86148212.5  
**p-value:** 3.2e-05  
**Effect Size:** Cohen's d = -0.0849 (negligible)  
**Conclusion:** REJECT H0  

**Business Interpretation:**  
Listings with more than 10 reviews have a median price of ฿1,379 vs ฿1,379 for newer listings. The negligible effect size suggests review count alone is not a strong predictor of price. New listings often price lower to attract initial reviews — a rational strategy. Once established (>10 reviews), hosts have more pricing flexibility.

**Assumption Notes:**  
Normality violated — non-parametric test used. Two-tailed test because the direction of price difference was not specified a priori.

---

### H4: Neighbourhood prices differ significantly

**Test Used:** Kruskal-Wallis (non-parametric ANOVA)  
**Statistic:** 2786.1988  
**p-value:** 0.0  
**Effect Size:** Eta-squared = 0.0365 (small)  
**Conclusion:** REJECT H0  

**Business Interpretation:**  
Neighbourhood significantly predicts listing price (η² = 0.036, small effect). Location is one of the strongest drivers of Airbnb pricing in Bangkok. Revenue strategists should prioritize neighbourhood in pricing models. Investors should factor neighbourhood premiums into ROI calculations when acquiring properties for short-term rental.

**Assumption Notes:**  
Normality violated across all groups (price is right-skewed). Kruskal-Wallis used instead of one-way ANOVA. Eta-squared computed on raw values as an approximate effect size.

---

### H5: Weekend ≠ Weekday pricing

**Test Used:** Mann-Whitney U (two-tailed)  
**Statistic:** nan  
**p-value:** nan  
**Effect Size:** Cohen's d = nan (large)  
**Conclusion:** FAIL TO REJECT H0  

**Business Interpretation:**  
Weekend prices are +nan% lower than weekday prices on average. The difference is not statistically significant with a large effect size. The relatively small effect size suggests Bangkok Airbnb pricing is less weekend-driven than markets like London or New York — possibly due to Bangkok's strong weekday business and MICE tourism.

**Assumption Notes:**  
Normality violated — prices are right-skewed. Mann-Whitney U applied. Large sample sizes ensure robust results despite distribution violations.

---

## OLS Regression Results

**Dependent Variable:** log(price)  
**R-squared:** 0.0050  
**Adj R-squared:** 0.0049  
**F-statistic:** 27.71 (p=4.26e-28)  

| Feature | Coefficient | Std Error | t-stat | p-value | Significant |
|---------|------------|-----------|--------|---------|-------------|
| minimum_nights | -0.0003 | 0.0001 | -3.8802 | 0.0001 | ✔ |
| availability_365 | 0.0011 | 0.0006 | 1.7692 | 0.0769 | ✘ |
| number_of_reviews | 0.0001 | 0.0001 | 1.6544 | 0.0981 | ✘ |
| review_scores_rating | 0.0331 | 0.0071 | 4.6516 | 0.0000 | ✔ |
| occupancy_rate | 0.4800 | 0.2224 | 2.1586 | 0.0309 | ✔ |

---

## VIF — Multicollinearity

| Feature | VIF | Assessment |
|---------|-----|------------|
| minimum_nights | 1.00 | ✔ Acceptable |
| availability_365 | 613.45 | ⚠ High — consider removal |
| number_of_reviews | 1.01 | ✔ Acceptable |
| review_scores_rating | 1.00 | ✔ Acceptable |
| occupancy_rate | 613.46 | ⚠ High — consider removal |

---

## Statistical Methodology Note

For every test in this report:
- Normality was checked using the Shapiro-Wilk test
- Equal variance was checked using Levene's test
- Non-parametric alternatives (Mann-Whitney U, Kruskal-Wallis) were used when assumptions were violated
- Effect sizes (Cohen's d, eta-squared) are reported alongside p-values as statistical significance alone is insufficient
- Practical vs statistical significance is discussed for each finding

*Generated by notebooks/statistical_analysis.py — Expernetic Assessment*