-- Q5. Classify every succeeded payment against settlements: ok, amount mismatch or unsettled.
SELECT p.payment_id,
       p.amount_cents AS paid,
       s.amount_cents AS settled,
       CASE WHEN s.payment_id IS NULL             THEN 'UNSETTLED'
            WHEN s.amount_cents <> p.amount_cents THEN 'AMOUNT_MISMATCH'
            ELSE 'OK' END AS recon_status
FROM payments p
LEFT JOIN settlements s ON s.payment_id = p.payment_id
WHERE p.status = 'succeeded'
ORDER BY p.payment_id;
