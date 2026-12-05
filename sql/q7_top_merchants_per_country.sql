-- Q7. Top 2 merchants per country by succeeded volume (RANK keeps ties; ROW_NUMBER would hide them).
WITH vol AS (
  SELECT m.country, m.name, SUM(p.amount_cents) AS volume_cents
  FROM payments p JOIN merchants m ON m.merchant_id = p.merchant_id
  WHERE p.status = 'succeeded'
  GROUP BY m.country, m.name
), ranked AS (
  SELECT vol.*, RANK() OVER (PARTITION BY country ORDER BY volume_cents DESC) AS rnk
  FROM vol
)
SELECT country, name, volume_cents, rnk
FROM ranked
WHERE rnk <= 2
ORDER BY country, rnk, name;
