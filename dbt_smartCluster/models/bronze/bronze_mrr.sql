WITH bronze_mrr AS (
    SELECT *
    FROM {{ source("postgres","mrr") }}
)

SELECT * FROM bronze_mrr