WITH historico AS (
    SELECT 
        "cd_cli" AS cd_cliente,
        "dt_upload",
        "vl_desconto"
    FROM {{ ref('bronze_historico') }}
    WHERE 
        CAST("dt_upload" AS DATE) BETWEEN (CURRENT_DATE - INTERVAL '1 year') AND CURRENT_DATE
),
historico_agg AS (
    SELECT
        cd_cliente,
        -- Substitui vírgula por ponto antes de converter
        SUM(CAST(REPLACE(vl_desconto, ',', '.') AS FLOAT)) AS total_desconto,
        COUNT(*) AS num_propostas
    FROM historico
    GROUP BY cd_cliente
),
dados_clientes AS (
    SELECT *
    FROM {{ ref('bronze_dados_clientes') }}
),
mrr AS (
    SELECT 
        "cliente" AS cd_cliente,
        "mrr_12m" AS mmr_12m
    FROM {{ ref('bronze_mrr') }}
)

SELECT
    dc.cd_cliente,
    ha.total_desconto,
    ha.num_propostas,
    m.mmr_12m
FROM dados_clientes dc
LEFT JOIN historico_agg ha ON dc.cd_cliente = ha.cd_cliente
LEFT JOIN mrr m ON dc.cd_cliente = m.cd_cliente
