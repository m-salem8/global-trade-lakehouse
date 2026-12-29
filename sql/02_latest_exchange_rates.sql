-- KPI 1 - Latest exchange rate per currency pair

WITH ranked_rates AS (
    SELECT
        date,
        base,
        quote,
        exchange_rate,
        ROW_NUMBER() OVER (
            PARTITION BY base, quote
            ORDER BY date DESC
        ) AS rn

    FROM global_trade.gold.v_exchange_rates
)

SELECT
    date,
    base,
    quote,
    exchange_rate

FROM ranked_rates

WHERE rn = 1

ORDER BY base, quote;