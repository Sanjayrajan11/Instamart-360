# User acceptance test report, version 1.0.1

Version 1.1.0 changed only the weather. Its tests are in the [QA report](QA_Report.md). The two reference cases, Base and Combined, were run again there.

Release tested: `Instamart_360_Final.pbix`, 25 December 2026. The cases come from section 10 of the business requirements document.

**Who ran them:** the build session ran these cases in Power BI Desktop. No business user has accepted the report yet, because this is an independent project.

**Result:** 17 cases, 17 PASS, 0 NOT TESTED, 0 FAIL.

| ID | Step | Expected result | Status | Seen in |
|---|---|---|---|---|
| UAT1 | Open Profit Simulator with Base case | Break-even 1,386. Monthly result -₹1,40,145 | PASS | Final file |
| UAT2 | Select Combined | Break-even 940. Monthly result ₹2,70,192 | PASS | Same evening build, and check 6 in the final file |
| UAT3 | Select Basket +₹50 | Break-even 1,072. Monthly result ₹1,12,848 | PASS | Check 6 in the final file. The scenario chart shows ₹1.13 lakh |
| UAT4 | Set delivery cost to ₹80 | Break-even shows "Not possible" | PASS | Final file |
| UAT5 | Press Reset | Sliders clear and the base case returns | PASS | Same evening build |
| UAT6 | Choose Q4 FY26 on Overview | GOV ₹7,881 Cr, adjusted EBITDA -₹858 Cr | PASS | Same evening build |
| UAT7 | Open Competitors | Benchmark quarter reads Q4 FY26. Instamart orders 112.6 | PASS | Final file |
| UAT8 | Select Rent on Store Economics | The building outline lights up. The card shows ₹11.2 per order | PASS | Final file |
| UAT9 | Refresh with the internet off | Weather shows "Not connected". Other pages still work | PASS | Isolated copy with a weather address that does not exist. The laptop stayed online |
| UAT10 | Run the pipeline twice | Row count stays at 474 facts | PASS | Windows, 19:13 IST, and again from an empty folder at 20:20 IST |
| UAT11 | Choose Amritsar on City Matrix with Top 5 selected | Amritsar joins the five cities with an orange ring. The card shows 15.5 of 100, rank 29 of 30 | PASS | Same evening build |
| UAT12 | Compare Chennai with two more cities on Weather | Three lines, a line at the current time and a shaded forecast | PASS | Same evening build |
| UAT13 | Select SQL database on Data Health | The log card shows 474 company facts | PASS | Final file |
| UAT14 | Run "Validate all measures" in DAX query view | 28 checks, 0 mismatches | PASS | Final file |
| UAT15 | Point at Q2 FY26 on the Overview chart | The tooltip shows that quarter only: 1,102 stores and 1,025 orders a store | PASS | Final file |
| UAT16 | Choose Q4 FY24, the first quarter | Every sentence is complete. Missing figures are explained | PASS | Final file |
| UAT17 | Point at Bengaluru on City Matrix | Score 67.4 of 100, rank 5 of 30, 4,408 people per sq km | PASS | Final file |

"Final file" and "Same evening build" are explained in the [QA report](QA_Report.md).

## Sign-off

| Role | Name | Date | Decision |
|---|---|---|---|
| Project owner | Sanjay | | |
