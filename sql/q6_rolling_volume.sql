-- Q6. Per merchant, daily succeeded volume and a rolling 3-calendar-row total.
-- Aggregate to the day grain first, then window over those rows (days with no payments have no row;
-- say so, and show a calendar join if the interviewer wants gaps filled).
WITH daily AS (
  SELECT merchant_id, date(created_at) AS day, SUM(amount_cents) AS volume_cents
  FROM payments
  WHERE status = 'succeeded'
  GROUP BY 1, 2
)
SELECT merchant_id, day, volume_cents,
       SUM(volume_cents) OVER (PARTITION BY merchant_id ORDER BY day
                               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS rolling_3_cents
FROM daily
ORDER BY merchant_id, day;
