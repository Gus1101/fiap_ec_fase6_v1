WITH bronze_nps_transacional_produto AS (
    SELECT *
    FROM {{ source("postgres","nps_transacional_produto") }}
)

SELECT * FROM bronze_nps_transacional_produto