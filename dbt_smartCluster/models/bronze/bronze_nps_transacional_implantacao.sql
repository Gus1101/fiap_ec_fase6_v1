WITH bronze_nps_transacional_implantacao AS (
    SELECT *
    FROM {{ source("postgres","nps_transacional_implantacao") }}
    WHERE "cod_cliente" IS NOT NULL
)

SELECT * FROM bronze_nps_transacional_implantacao