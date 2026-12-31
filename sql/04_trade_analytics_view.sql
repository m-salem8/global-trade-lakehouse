CREATE OR REPLACE VIEW global_trade.gold.v_trade_enriched AS

SELECT
    f.*,

    r.country_name AS reporter_country,
    p.country_name AS partner_country,
    p.is_world AS is_world_total,

    pr.product_name,
    pr.product_category,
    pr.is_solar_specific

FROM global_trade.gold.fact_trade f

LEFT JOIN global_trade.gold.dim_country r
    ON f.reporter_code = r.country_code

LEFT JOIN global_trade.gold.dim_country p
    ON f.partner_code = p.country_code

LEFT JOIN global_trade.gold.dim_product pr
    ON f.hs_code = pr.hs_code;