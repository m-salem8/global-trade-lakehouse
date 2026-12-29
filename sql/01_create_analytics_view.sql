-- Create exchange rate analytics view

CREATE OR REPLACE VIEW global_trade.gold.v_exchange_rates AS

SELECT
    d.date,
    d.year,
    d.month,
    d.month_name,
    b.currency_code AS base,
    q.currency_code AS quote,
    f.exchange_rate

FROM global_trade.gold.fact_exchange_rates AS f

JOIN global_trade.gold.dim_date AS d
    ON f.date_key = d.date_key

JOIN global_trade.gold.dim_currency AS b
    ON f.base_currency_key = b.currency_key

JOIN global_trade.gold.dim_currency AS q
    ON f.quote_currency_key = q.currency_key;