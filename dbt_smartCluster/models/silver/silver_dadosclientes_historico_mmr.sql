WITH historico_agg AS (
    SELECT
        "cd_cli" AS cd_cliente,
        SUM(CAST(REPLACE(vl_desconto, ',', '.') AS FLOAT)) AS total_desconto,
        MAX(dt_upload) AS ultima_data_upload,
        COUNT(*) AS num_propostas
    FROM {{ ref('bronze_historico') }}
    GROUP BY "cd_cli"
),
mrr_agg AS (
    SELECT
        "cliente" AS cd_cliente,
        MAX("mrr_12m") AS mmr_12m
    FROM {{ ref('bronze_mrr') }}
    GROUP BY "cliente"
),
dados_clientes AS (
    SELECT *
    FROM {{ ref('bronze_dados_clientes') }}
)

SELECT
    dc.*,
    h.total_desconto,
    h.num_propostas,
    h.ultima_data_upload,
    m.mmr_12m
FROM dados_clientes dc
LEFT JOIN historico_agg h
    ON dc.cd_cliente = h.cd_cliente
LEFT JOIN mrr_agg m
    ON dc.cd_cliente = m.cd_cliente
