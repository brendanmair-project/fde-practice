-- Q4. Payments refunded for more than they were worth. Aggregate refunds FIRST: joining
-- refunds straight onto payments and summing payment amounts would fan out and double count.
SELECT p.payment_id, p.amount_cents, r.refunded_cents, r.refunded_cents - p.amount_cents AS excess_cents
FROM payments p
JOIN (SELECT payment_id, SUM(amount_cents) AS refunded_cents
      FROM refunds GROUP BY payment_id) r ON r.payment_id = p.payment_id
WHERE r.refunded_cents > p.amount_cents
ORDER BY p.payment_id;
