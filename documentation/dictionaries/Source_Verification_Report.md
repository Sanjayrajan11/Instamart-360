# Data verification report

Documents were read on 25 December 2026. The check runs again on every full pipeline run. Row-level results, with page and link, are in `data/processed/fact_metric_audit.csv`.

**Traceable and verified are different.** Traceable means the source of a value is recorded. Verified means the value was compared with the original document. Every value in the project is traceable. Not every value is verified.

## Company figures: 474 values

| Class | Instamart | Blinkit | Zepto | All |
|---|---|---|---|---|
| Officially verified: matches a company document | 113 | 95 | 108 | **316** |
| Independently derived and reconciled: rebuilt from its inputs | 91 | 19 | 48 | **158** |
| Secondary source only | 0 | 0 | 0 | **0** |
| Unverified | 0 | 0 | 0 | **0** |
| Mismatch | 0 | 0 | 0 | **0** |

"Unavailable" figures are left blank and shown as N/A. Examples are Blinkit GOV after Q1 FY26 and any Zepto figure after Q4 FY26.

## The 41 values that were open

They were read again in Eternal's and Swiggy's own PDF files.

| Values | Before | Now | Evidence |
|---|---|---|---|
| Instamart contribution margin, Q1 FY26 and Q2 FY26 (2) | Unverified | Officially verified | Swiggy Q1 FY26 and Q2 FY26 letters, highlights |
| Blinkit figures for Q3 FY25 to Q1 FY26 (10) | 8 secondary, 2 unverified | Officially verified | Eternal Q1 FY26 letter, Annexure A, pages 13 and 14 |
| Blinkit figures for Q2 FY26 to Q2 FY27 (17) | 13 secondary, 4 unverified | Officially verified | Eternal Q2 FY27 letter, Annexure A, page 14 |
| Zepto orders per day, Q1 FY24 to Q4 FY26 (12) | Unverified | Derived and reconciled | Orders ÷ days in the quarter |

## Corrections

| Figure | Old value, from a tracker | New value, from Eternal |
|---|---|---|
| Blinkit contribution margin, Q4 FY26 | 4.2% | **5.4%** |
| Blinkit net order value, Q1 FY26 | ₹9,206 crore | **₹9,203 crore** |
| Blinkit adjusted EBITDA margin, Q4 FY25 | -1.9% of GOV | **-2.4% of NOV**, the measure used for every other quarter |

57 Blinkit values were added from the same annexures, for Q1 FY25 to Q2 FY27.

## Not verified against an original

| Data | Used for | What was read | Effect |
|---|---|---|---|
| City population, density and internet homes | City score | Published copies of Census 2011 tables | The ranking could change if a copy has an error |
| State income 2024-25 | City score and matrix | A published copy of an RBI table | Same |
| Store costs | Break-even and simulator | JM Financial report, February 2024, pages 6 to 11. It is the original report, but its costs are estimates for Blinkit | The break-even is an estimate. Labelled EST. on the page |
| CBRE and ThePrint figures | Cross-check only | Search extracts | Not used in the model |
| Holidays 2027 | Holiday list | A copy of the DoPT order | Low |
| Weather | Weather pages | Open-Meteo, read directly | Values come from weather models, not from stations |

## Notes

1. Contribution in rupees is the reported margin multiplied by GOV. The margin has one decimal, so the result is accurate to about ₹5 crore.
2. Zepto figures come from a draft offer document. The company can still revise it.
3. The JM Financial table also lists ₹2 of platform discount per order. The model leaves it out. With it, break-even would be 1,511 orders a day in place of 1,386.
4. NOV, NRV and GOV are different measures. The competitor page names the measure each time.
