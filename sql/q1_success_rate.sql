-- Q1. Per day and processor: attempts, successes and success rate. Pending is not an outcome yet.
SELECT date(created_at)                                         AS day,
       processor,
       COUNT(*)                                                 AS attempts,
       SUM(status = 'succeeded')                                AS succeeded,
       ROUND(1.0 * SUM(status = 'succeeded') / COUNT(*), 2)     AS success_rate
FROM payments
WHERE status <> 'pending'
GROUP BY 1, 2
ORDER BY 1, 2;
