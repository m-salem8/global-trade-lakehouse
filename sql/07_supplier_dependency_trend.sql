WITH yearly_imports AS (

    SELECT
        reporting_year,
        hs_code,
        classification_code,
        product_name,

        SUM(
            CASE WHEN partner_code = '156'
                THEN trade_value_usd
            END
        ) AS china_imports,

        SUM(
            CASE WHEN is_world_total = TRUE
                THEN trade_value_usd
            END
        ) AS world_imports

    FROM global_trade.gold.v_trade_enriched

    WHERE reporter_code = '276'
        AND flow_code = 'M'

    GROUP BY
        reporting_year,
        hs_code,
        classification_code,
        product_name
)

SELECT
    reporting_year,
    product_name,
    china_imports,
    world_imports,

    ROUND(
        100.0 * china_imports
        / NULLIF(world_imports, 0),
        2
    ) AS china_share_pct

FROM yearly_imports

ORDER BY
    product_name,
    reporting_year;