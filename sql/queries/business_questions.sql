-- Q1 Why does Instamart report losses? Contribution versus cost below contribution.
SELECT fiscal_quarter, contribution_cr, adj_ebitda_cr - contribution_cr AS below_contribution_cr, adj_ebitda_cr
FROM vw_company_wide WHERE short_name='Instamart' AND contribution_cr IS NOT NULL ORDER BY quarter_index;
-- Q2 Is store expansion improving profitability? Net new stores beside the change in EBITDA.
SELECT fiscal_quarter, net_new_stores, ebitda_change_cr, ebitda_direction FROM vw_company_growth WHERE short_name='Instamart' ORDER BY quarter_index;
-- Q3 Is store productivity improving?
WITH p AS (SELECT fiscal_quarter, quarter_index, orders_per_store_day, FIRST_VALUE(orders_per_store_day) OVER (ORDER BY quarter_index) AS first_value,
  MAX(orders_per_store_day) OVER (ORDER BY quarter_index ROWS UNBOUNDED PRECEDING) AS peak_to_date FROM vw_company_wide WHERE short_name='Instamart')
SELECT fiscal_quarter, orders_per_store_day, orders_per_store_day - peak_to_date AS gap_to_peak FROM p ORDER BY quarter_index;
-- Q4 Which competitor performs better on comparable measures? Last quarter reported by all three.
SELECT * FROM vw_peer_rank WHERE companies_reporting=3 AND quarter_index=(SELECT MAX(quarter_index) FROM vw_peer_rank WHERE companies_reporting=3) ORDER BY rank_ebitda_per_order;
