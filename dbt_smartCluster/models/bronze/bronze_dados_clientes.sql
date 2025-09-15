WITH bronze_dados_clientes AS (
    SELECT *
    FROM (
        SELECT *,
               ROW_NUMBER() OVER (PARTITION BY "cd_cliente" ORDER BY "cd_cliente") as rn
        FROM {{ source("postgres","dados_clientes") }}
    ) t
    WHERE rn = 1
)
SELECT * FROM bronze_dados_clientes
