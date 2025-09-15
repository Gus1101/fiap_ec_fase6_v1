WITH bronze_contratacoes_ultimos_12_meses AS (
    SELECT *
    FROM {{ source("postgres","contratacoes_ultimos_12_meses") }}
)

SELECT * FROM bronze_contratacoes_ultimos_12_meses