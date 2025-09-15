WITH bronze_historico AS (
    SELECT *
    FROM (
        SELECT *,
               ROW_NUMBER() OVER (PARTITION BY "nr_proposta" ORDER BY "nr_proposta") AS rn
        FROM {{ source("postgres","historico") }}
    ) t
    WHERE rn = 1
)
SELECT *
FROM bronze_historico
