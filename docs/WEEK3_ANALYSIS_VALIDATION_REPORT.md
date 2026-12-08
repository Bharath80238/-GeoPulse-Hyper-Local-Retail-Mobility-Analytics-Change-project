# GeoPulse – Week 3 Analysis & Validation Report

## 1. Overview

Week 3 focused on retail site intelligence, pedestrian catchment analysis, cross-shopping affinity, store cannibalization risk, and commercial monetization.

The objective was to transform pedestrian footfall and retail-site information into analytical insights that can support location evaluation and retail planning.

## 2. Store Viability Index (SVI)

The Store Viability Index evaluates the commercial potential of retail locations using four weighted components:

- Volume Score: 35%
- Stability Score: 25%
- Weekend Surge Score: 20%
- Precinct Synergy Score: 20%

### Viability classification

| Score | Classification |
|---|---|
| 80 and above | Tier 1 – Flagship Catchment |
| 65–79.99 | Tier 2 – High-Yield Commercial Hub |
| 50–64.99 | Tier 3 – Moderate Local Catchment |
| Below 50 | Tier 4 – Peripheral / Low-Footfall |

The output contains 58 ranked retail locations.

## 3. Pedestrian Catchment Analysis

Pedestrian catchments were evaluated using geographical distance and a spatial gravity model.

| Catchment zone | Radius |
|---|---:|
| Primary | 300 metres |
| Secondary | 600 metres |
| Tertiary | 1,000 metres |

The gravity model uses a decay exponent of 1.5.

The effective capture potential is calculated using:

`0.60 × Primary Pool + 0.25 × Secondary Pool + 0.10 × Tertiary Pool`

### Key results

- Total catchments evaluated: 58
- Mean effective capture potential: 4,132.49
- Highest reported capture potential: 8,834.4
- Australia on Collins and Collins St (North) share the top rank.

## 4. Cross-Shopping Affinity Analysis

The cross-shopping module evaluates potential relationships between five retail categories.

It generates 25 origin-destination category combinations using predefined co-visit propensity parameters.

Bidirectional synergy is calculated as:

`((Forward Propensity + Reverse Propensity) / 2) × 100`

The output helps identify potential complementary retail categories and multi-stop shopping opportunities.

**Limitation:** The propensity values are predefined benchmark assumptions. They should not be interpreted as observed customer transactions or verified purchasing behaviour.

## 5. Store Cannibalization Risk Analysis

The cannibalization module evaluates pairs of retail sensor locations within a 350-metre distance threshold.

The Cannibalization Risk Index considers:
- Distance between locations
- Relative pedestrian footfall
- Spatial distance decay

### Results

| Risk category | Number of pairs |
|---|---:|
| Critical | 5 |
| Moderate | 26 |
| Low / Synergistic | 117 |
| Total | 148 |

The highest reported risk index is 82.83.

**Limitation:** Sensor proximity and footfall similarity indicate potential spatial overlap. They do not independently prove actual store-level sales cannibalization.

## 6. Catchment Monetization Analysis

The monetization module estimates potential retail turnover and sustainable rent using tenant-specific commercial assumptions.

The model considers:
- Estimated pedestrian traffic
- Tenant conversion rates
- Average transaction values
- Store Viability Index adjustment
- Occupancy cost ratios
- An assumed 80 sqm retail footprint for rent-per-sqm calculations

### Key results

| Metric | Estimated value |
|---|---:|
| Locations modeled | 58 |
| Network annual turnover | AUD 228,083,392.66 |
| Mean annual turnover per site | AUD 3,932,472.29 |
| Mean sustainable rent per sqm | AUD 6,389.41 |

**Limitation:** These figures are modeled estimates, not actual store revenue, verified customer spending, or observed market rent.

## 7. Data Quality Validation

Five generated CSV reports were checked:

- Store viability rankings
- Pedestrian catchment radii
- Cross-shopping affinity matrix
- Store cannibalization risk
- Catchment monetization estimates

| Validation metric | Result |
|---|---:|
| Total rows checked | 347 |
| Missing cells | 0 |
| Exact duplicate rows | 0 |

Additional range checks found no invalid values in the tested fields:
- Store viability index: 0–100
- Forward and reverse propensity: 0–1
- Cannibalization risk index: 0–100
- Distance: Non-negative
- Estimated monthly turnover: Non-negative

These checks validate basic data structure and selected value ranges. They do not independently establish the correctness of every model formula or assumption.

## 8. Validation Observations and Limitations

The following points were identified during source-code review:

1. Catchment capture weights total 95% (60% + 25% + 10%). The remaining 5% is not allocated in the current formula.
2. The weekend surge score uses min-max scaling, while its code comment describes balanced elasticity around 1.0. The description should be clarified.
3. The cannibalization analysis uses a 350-metre pair-selection threshold, while its critical-risk recommendation mentions 300 metres.
4. Cross-shopping propensity values are predefined assumptions rather than observed co-visit measurements.
5. Monetization outputs depend on assumed conversion rates, average transaction values, trading hours, occupancy cost ratios, and store size.

These observations are documented for transparency. The original analysis scripts and generated reports have not been modified as part of this review.

## 9. Conclusion

Week 3 produced five important retail intelligence outputs: store viability rankings, pedestrian catchment analysis, cross-shopping affinity, cannibalization risk assessment, and catchment monetization estimates.

The generated reports provide a foundation for evaluating potential retail locations and understanding spatial commercial opportunities.

The findings should be interpreted as analytical indicators and modeled estimates, subject to the assumptions and limitations documented above.

---

**Project:** GeoPulse – Hyper-Local Retail & Mobility Analytics
**Phase:** Week 3 Analysis and Validation
