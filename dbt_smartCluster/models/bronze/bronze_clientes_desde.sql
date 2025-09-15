WITH bronze_clientes AS (
    SELECT *
    FROM {{ source("postgres","clientes_desde") }}
)

SELECT * FROM bronze_clientes