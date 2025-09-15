WITH bronze_nps_transacional_suporte AS (
    SELECT *
    FROM {{ source("postgres","nps_transacional_suporte") }}
)

SELECT * FROM bronze_nps_transacional_suporte