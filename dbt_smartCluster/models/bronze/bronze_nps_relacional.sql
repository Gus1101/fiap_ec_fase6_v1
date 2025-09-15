WITH bronze_nps_relacional AS (
    SELECT *
    FROM {{ source("postgres","nps_relacional") }}
)

SELECT * FROM bronze_nps_relacional