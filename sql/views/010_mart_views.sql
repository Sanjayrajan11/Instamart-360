-- Analytical views. Dropped and rebuilt on every run so that a view change ships with the code.
DROP VIEW IF EXISTS vw_run_history;
DROP VIEW IF EXISTS vw_peer_rank;
DROP VIEW IF EXISTS vw_company_growth;
DROP VIEW IF EXISTS vw_company_wide;
CREATE VIEW vw_company_wide AS
WITH base AS (
  SELECT c.company, c.short_name, c.order_value_basis, q.quarter_key, q.fiscal_quarter, q.quarter_end, q.quarter_index, q.days_in_quarter,
         m.metric, f.value
  FROM fact_company_quarterly f
  JOIN dim_company c ON c.company_key = f.company_key
  JOIN dim_quarter q ON q.quarter_key = f.quarter_key
  JOIN dim_metric  m ON m.metric_key  = f.metric_key)
SELECT company, short_name, order_value_basis, quarter_key, fiscal_quarter, quarter_end, quarter_index, days_in_quarter,
  MAX(CASE WHEN metric='orders' THEN value END) AS orders_mn,
  MAX(CASE WHEN metric='order_value_gov' THEN value END) AS gov_cr,
  MAX(CASE WHEN metric='order_value_nov' THEN value END) AS nov_cr,
  MAX(CASE WHEN metric='order_value_nrv' THEN value END) AS nrv_cr,
  MAX(CASE WHEN metric='revenue' THEN value END) AS revenue_cr,
  MAX(CASE WHEN metric='adj_ebitda' THEN value END) AS adj_ebitda_cr,
  MAX(CASE WHEN metric='contribution_margin' THEN value END) AS contribution_cr,
  MAX(CASE WHEN metric='dark_stores_end' THEN value END) AS dark_stores,
  MAX(CASE WHEN metric='orders_per_store_per_day' THEN value END) AS orders_per_store_day
FROM base
GROUP BY company, short_name, order_value_basis, quarter_key, fiscal_quarter, quarter_end, quarter_index, days_in_quarter;
CREATE VIEW vw_company_growth AS
WITH w AS (
  SELECT v.*,
    LAG(orders_mn)     OVER p AS prev_orders,  LAG(revenue_cr)    OVER p AS prev_revenue,
    LAG(adj_ebitda_cr) OVER p AS prev_ebitda,  LAG(dark_stores)   OVER p AS prev_stores,
    LAG(quarter_index) OVER p AS prev_index,
    LAG(orders_mn, 4)  OVER p AS ly_orders,    LAG(quarter_index, 4) OVER p AS ly_index,
    LEAD(orders_mn)    OVER p AS next_orders,
    AVG(orders_mn)     OVER (PARTITION BY company ORDER BY quarter_index ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) AS orders_rolling4,
    SUM(adj_ebitda_cr) OVER (PARTITION BY company ORDER BY quarter_index ROWS UNBOUNDED PRECEDING) AS ebitda_running_total
  FROM vw_company_wide v
  WINDOW p AS (PARTITION BY company ORDER BY quarter_index))
SELECT company, short_name, fiscal_quarter, quarter_index, orders_mn, revenue_cr, adj_ebitda_cr, dark_stores, orders_rolling4, ebitda_running_total,
  CASE WHEN prev_index = quarter_index - 1 THEN 100.0 * (orders_mn / NULLIF(prev_orders, 0) - 1) END AS orders_qoq_pct,
  CASE WHEN ly_index = quarter_index - 4 THEN 100.0 * (orders_mn / NULLIF(ly_orders, 0) - 1) END AS orders_yoy_pct,
  CASE WHEN prev_index = quarter_index - 1 THEN 100.0 * (revenue_cr / NULLIF(prev_revenue, 0) - 1) END AS revenue_qoq_pct,
  CASE WHEN prev_index = quarter_index - 1 THEN adj_ebitda_cr - prev_ebitda END AS ebitda_change_cr,
  CASE WHEN prev_index = quarter_index - 1 AND adj_ebitda_cr < 0 AND adj_ebitda_cr < prev_ebitda THEN 'Loss widened'
       WHEN prev_index = quarter_index - 1 AND adj_ebitda_cr < 0 AND adj_ebitda_cr > prev_ebitda THEN 'Loss narrowed'
       WHEN prev_index = quarter_index - 1 AND adj_ebitda_cr >= 0 AND prev_ebitda < 0 THEN 'Turned positive'
       WHEN prev_index = quarter_index - 1 AND adj_ebitda_cr >= 0 THEN 'Positive' END AS ebitda_direction,
  CASE WHEN prev_index = quarter_index - 1 THEN dark_stores - prev_stores END AS net_new_stores
FROM w;
CREATE VIEW vw_peer_rank AS
SELECT fiscal_quarter, quarter_index, company, orders_mn, dark_stores, orders_per_store_day, adj_ebitda_cr,
  10.0 * adj_ebitda_cr / NULLIF(orders_mn, 0) AS ebitda_per_order,
  RANK() OVER (PARTITION BY fiscal_quarter ORDER BY orders_mn DESC) AS rank_orders,
  RANK() OVER (PARTITION BY fiscal_quarter ORDER BY orders_per_store_day DESC) AS rank_productivity,
  RANK() OVER (PARTITION BY fiscal_quarter ORDER BY 10.0 * adj_ebitda_cr / NULLIF(orders_mn, 0) DESC) AS rank_ebitda_per_order,
  COUNT(*) OVER (PARTITION BY fiscal_quarter) AS companies_reporting
FROM vw_company_wide
WHERE orders_mn IS NOT NULL AND orders_per_store_day IS NOT NULL AND adj_ebitda_cr IS NOT NULL;
CREATE VIEW vw_run_history AS
SELECT r.run_id, r.started_at, r.duration_seconds, r.status, r.host, r.database_kind, r.rows_written,
  SUM(CASE WHEN s.status='FAILED' THEN 1 ELSE 0 END) AS failed_steps,
  SUM(CASE WHEN s.status='SKIPPED' THEN 1 ELSE 0 END) AS skipped_steps
FROM etl_run r LEFT JOIN etl_step s ON s.run_id = r.run_id
GROUP BY r.run_id, r.started_at, r.duration_seconds, r.status, r.host, r.database_kind, r.rows_written;
