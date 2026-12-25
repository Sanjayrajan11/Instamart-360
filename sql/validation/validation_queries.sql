-- Each query returns zero rows when the data is sound.
-- V1 duplicate grain
SELECT company_key, quarter_key, metric_key, COUNT(*) AS n FROM fact_company_quarterly GROUP BY company_key, quarter_key, metric_key HAVING COUNT(*) > 1;
-- V2 orphaned company, quarter or metric
SELECT f.* FROM fact_company_quarterly f LEFT JOIN dim_company c ON c.company_key=f.company_key LEFT JOIN dim_quarter q ON q.quarter_key=f.quarter_key LEFT JOIN dim_metric m ON m.metric_key=f.metric_key WHERE c.company_key IS NULL OR q.quarter_key IS NULL OR m.metric_key IS NULL;
-- V3 negative volume or store count
SELECT f.* FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key WHERE m.metric IN ('orders','dark_stores_end','revenue','store_area') AND f.value <= 0;
-- V4 audit mismatches
SELECT * FROM fact_metric_audit WHERE status='MISMATCH';
-- V5 GOV that does not equal orders x AOV within 1 percent (Instamart)
SELECT o.quarter_key, g.value AS gov, o.value*a.value/10 AS orders_x_aov
FROM fact_company_quarterly o
JOIN dim_metric mo ON mo.metric_key=o.metric_key AND mo.metric='orders'
JOIN fact_company_quarterly a ON a.company_key=o.company_key AND a.quarter_key=o.quarter_key
JOIN dim_metric ma ON ma.metric_key=a.metric_key AND ma.metric='aov_gross'
JOIN fact_company_quarterly g ON g.company_key=o.company_key AND g.quarter_key=o.quarter_key
JOIN dim_metric mg ON mg.metric_key=g.metric_key AND mg.metric='order_value_gov'
WHERE ABS(g.value - o.value*a.value/10) > 0.01*g.value;
