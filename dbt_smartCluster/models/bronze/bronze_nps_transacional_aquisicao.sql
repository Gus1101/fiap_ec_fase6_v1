WITH bronze_nps_transacional_aquisicao AS (
    SELECT *
    FROM {{ source("postgres","nps_transacional_aquisicao") }}
    WHERE "cod_cliente" IS NOT NULL
)
SELECT * 
FROM bronze_nps_transacional_aquisicao