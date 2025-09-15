WITH dados_clientes AS (
    SELECT *
    FROM {{ ref('bronze_dados_clientes') }}
),
clientes_desde AS (
    SELECT 
        "cliente" AS cd_cliente,
        *
    FROM {{ ref('bronze_clientes_desde') }}
),
mrr AS (
    SELECT 
        "cliente" AS cd_cliente,
        *
    FROM {{ ref('bronze_mrr') }}
)

SELECT 
    dc.*,
    cd.cd_cliente AS cliente_cd,
    cd.cliente_desde,
    m.cd_cliente AS cliente_mrr,
    m.mrr_12m  
FROM dados_clientes dc
LEFT JOIN clientes_desde cd ON dc.cd_cliente = cd.cd_cliente
LEFT JOIN mrr m ON dc.cd_cliente = m.cd_cliente
