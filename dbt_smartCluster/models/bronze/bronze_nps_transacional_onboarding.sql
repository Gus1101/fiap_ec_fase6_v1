WITH bronze_nps_transacional_onboarding AS (
    SELECT *
    FROM {{ source("postgres","nps_transacional_onboarding") }}
    WHERE "cod_cliente" IS NOT NULL
)

SELECT * FROM bronze_nps_transacional_onboarding