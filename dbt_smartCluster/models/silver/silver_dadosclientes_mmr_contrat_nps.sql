WITH dados_clientes AS (
    SELECT *
    FROM {{ ref('bronze_dados_clientes') }}
),

-- Contratações agregadas
contratacoes_agg AS (
    SELECT
        "cd_cliente" AS con_cd_cliente,
        SUM(CAST(vlr_contratacoes_12m AS DOUBLE PRECISION)) AS vlr_contratacoes_12m
    FROM {{ ref('bronze_contratacoes_ultimos_12_meses') }}
    GROUP BY "cd_cliente"
),

-- MRR agregado
mrr_agg AS (
    SELECT
        "cliente" AS mmr_cd_cliente,
        MAX("mrr_12m") AS mmr_12m
    FROM {{ ref('bronze_mrr') }}
    GROUP BY "cliente"
),

-- NPS Relacional agregado
nps_relacional_agg AS (
    SELECT
        "metadata_codcliente" AS nps_r_cd_cliente,
        MAX(resposta_nps) AS nota_nps_relacional
    FROM {{ ref('bronze_nps_relacional') }}
    GROUP BY "metadata_codcliente"
),

-- NPS Aquisição agregado
nps_aquisicao_agg AS (
    SELECT
        "cod_cliente" AS nps_a_cd_cliente,
        MAX(nota_nps) AS nota_nps_aquisicao
    FROM {{ ref('bronze_nps_transacional_aquisicao') }}
    GROUP BY "cod_cliente"
),

-- NPS Implantação agregado
nps_implantacao_agg AS (
    SELECT
        "cod_cliente" AS nps_i_cd_cliente,
        MAX(nota_nps) AS nota_nps_implantacao
    FROM {{ ref('bronze_nps_transacional_implantacao') }}
    GROUP BY "cod_cliente"
),

-- NPS Produto agregado
nps_produto_agg AS (
    SELECT
        "cod_t" AS nps_p_cd_cliente,
        MAX(nota) AS nota_nps_produto
    FROM {{ ref('bronze_nps_transacional_produto') }}
    GROUP BY "cod_t"
),

-- NPS Suporte agregado
nps_suporte_agg AS (
    SELECT
        "cliente" AS nps_s_cd_cliente,
        MAX(grupo_nps) AS grupo_nps,
        MAX(
            CASE 
                WHEN grupo_nps = 'detrator' THEN 5
                WHEN grupo_nps = 'promotor' THEN 9
                WHEN grupo_nps = 'passivo' THEN 7
                ELSE NULL
            END
        ) AS nps_s_score
    FROM {{ ref('bronze_nps_transacional_suporte') }}
    GROUP BY "cliente"
)

SELECT
    dc.*,
    c.vlr_contratacoes_12m,
    m.mmr_12m,
    nr.nota_nps_relacional,
    na.nota_nps_aquisicao,
    ni.nota_nps_implantacao,
    np.nota_nps_produto,
    ns.grupo_nps,
    ns.nps_s_score
FROM dados_clientes dc
LEFT JOIN contratacoes_agg c ON dc.cd_cliente = c.con_cd_cliente
LEFT JOIN mrr_agg m ON dc.cd_cliente = m.mmr_cd_cliente
LEFT JOIN nps_relacional_agg nr ON dc.cd_cliente = nr.nps_r_cd_cliente
LEFT JOIN nps_aquisicao_agg na ON dc.cd_cliente = na.nps_a_cd_cliente
LEFT JOIN nps_implantacao_agg ni ON dc.cd_cliente = ni.nps_i_cd_cliente
LEFT JOIN nps_produto_agg np ON dc.cd_cliente = np.nps_p_cd_cliente
LEFT JOIN nps_suporte_agg ns ON dc.cd_cliente = ns.nps_s_cd_cliente
