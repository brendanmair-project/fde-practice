-- Q2. Succeeded payments with no settlement more than 2 days after creation (as of 2026-03-10).
SELECT p.payment_id, p.merchant_id, p.amount_cents, p.created_at
FROM payments p
LEFT JOIN settlements s ON s.payment_id = p.payment_id
WHERE p.status = 'succeeded'
  AND s.payment_id IS NULL
  AND p.created_at < datetime('2026-03-10', '-2 days')
ORDER BY p.payment_id;
