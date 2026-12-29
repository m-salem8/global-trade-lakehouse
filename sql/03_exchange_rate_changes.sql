-- KPI 2 - Exchange rate percentage change

WITH rates AS (
    SELECT
        date,
        base,
        quote,
        exchange_rate,
        LAG(exchange_rate) OVER (
            PARTITION BY base, quote
            ORDER BY date
        ) AS previous_rate

    FROM global_trade.gold.v_exchange_rates
)

SELECT
    date,
    base,
    quote,
    exchange_rate,
    previous_rate,
    ROUND(
        (exchange_rate - previous_rate)
        / NULLIF(previous_rate, 0) * 100,
        4
    ) AS change_pct

FROM rates

ORDER BY base, quote, date;