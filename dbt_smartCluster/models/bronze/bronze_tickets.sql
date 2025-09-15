WITH bronze_tickets AS (
    SELECT *
    FROM {{ source("postgres","tickets") }}
)

SELECT * FROM bronze_tickets