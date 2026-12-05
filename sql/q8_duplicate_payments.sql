-- Q8. Suspected duplicate charges: same merchant, amount and currency within 10 minutes.
-- The a.payment_id < b.payment_id predicate stops each pair appearing twice.
SELECT a.payment_id AS first_id, b.payment_id AS second_id,
       a.merchant_id, a.amount_cents,
       ROUND((julianday(b.created_at) - julianday(a.created_at)) * 1440, 1) AS minutes_apart
FROM payments a
JOIN payments b
  ON  b.merchant_id  = a.merchant_id
  AND b.amount_cents = a.amount_cents
  AND b.currency     = a.currency
  AND b.payment_id   > a.payment_id
  AND (julianday(b.created_at) - julianday(a.created_at)) * 1440 BETWEEN 0 AND 10
ORDER BY first_id, second_id;
