-- Q3. The most recent succeeded payment per merchant (ties broken by the higher payment_id).
SELECT merchant_id, payment_id, amount_cents, created_at
FROM (
  SELECT p.*,
         ROW_NUMBER() OVER (PARTITION BY merchant_id
                            ORDER BY created_at DESC, payment_id DESC) AS rn
  FROM payments p
  WHERE status = 'succeeded'
) x
WHERE rn = 1
ORDER BY merchant_id;
