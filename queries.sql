-- name: duplicate_serials
-- Serial numbers assigned to more than one device
SELECT serial_no, COUNT(*) AS devices, GROUP_CONCAT(DISTINCT factory) AS factories
FROM devices GROUP BY serial_no HAVING COUNT(*) > 1 ORDER BY devices DESC, serial_no;

-- name: missing_tests
-- Devices that skipped a required test station
WITH stations AS (SELECT DISTINCT station FROM test_results)
SELECT d.serial_no, d.factory, s.station
FROM devices d CROSS JOIN stations s
LEFT JOIN test_results t ON t.device_id = d.device_id AND t.station = s.station
WHERE t.test_id IS NULL ORDER BY d.factory, s.station;

-- name: first_pass_failure_rate
-- First-attempt failure rate by factory and station, ranked
WITH attempts AS (
  SELECT d.factory, t.station, t.result,
         ROW_NUMBER() OVER (PARTITION BY t.device_id, t.station ORDER BY t.tested_at) AS attempt
  FROM test_results t JOIN devices d USING (device_id))
SELECT factory, station, COUNT(*) AS tested,
       SUM(result = 'FAIL') AS failed,
       ROUND(100.0 * SUM(result = 'FAIL') / COUNT(*), 2) AS fail_pct,
       RANK() OVER (ORDER BY 1.0 * SUM(result = 'FAIL') / COUNT(*) DESC) AS rank
FROM attempts WHERE attempt = 1 GROUP BY factory, station ORDER BY rank;

-- name: repeat_failures
-- Devices that failed the same station more than once
SELECT d.serial_no, d.factory, t.station, COUNT(*) AS failures
FROM test_results t JOIN devices d USING (device_id)
WHERE t.result = 'FAIL'
GROUP BY d.device_id, t.station HAVING COUNT(*) > 1 ORDER BY d.factory, t.station;

-- name: sla_breaches
-- Tickets resolved after their target (P1 8h, P2 24h, P3 72h)
WITH aged AS (
  SELECT priority, (julianday(resolved_at) - julianday(opened_at)) * 24 AS hours FROM tickets)
SELECT priority, COUNT(*) AS tickets, ROUND(AVG(hours), 1) AS avg_hours,
       ROUND(100.0 * SUM(hours > CASE priority WHEN 'P1' THEN 8 WHEN 'P2' THEN 24 ELSE 72 END) / COUNT(*), 1) AS breach_pct
FROM aged GROUP BY priority ORDER BY priority;
