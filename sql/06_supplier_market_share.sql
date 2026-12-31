WITH import_totals AS (

    SELECT
        hs_code,
        product_name,
        classification_code,
        partner_country,
        is_world_total,
        SUM(trade_value_usd) AS import_value_usd

    FROM global_trade.gold.v_trade_enriched

    WHERE reporting_year = 2025
        AND reporter_code = '276'
        AND flow_code = 'M'

    GROUP BY
        hs_code,
        product_name,
        classification_code,
        partner_country,
        is_world_total
),

world_totals AS (

    SELECT
        hs_code,
        classification_code,
        import_value_usd AS world_import_value_usd

    FROM import_totals
    WHERE is_world_total = TRUE
)

SELECT
    p.product_name,
    p.partner_country,
    p.import_value_usd,
    w.world_import_value_usd,

    ROUND(
        100.0 * p.import_value_usd
        / NULLIF(w.world_import_value_usd, 0),
        2
    ) AS import_share_pct

FROM import_totals p

LEFT JOIN world_totals w
    ON p.hs_code = w.hs_code
    AND p.classification_code <=> w.classification_code

WHERE p.is_world_total = FALSE

ORDER BY
    p.product_name,
    import_share_pct DESC;