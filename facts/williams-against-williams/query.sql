SELECT composer, title, won
FROM records
WHERE composer IN (
    SELECT composer FROM records GROUP BY composer HAVING COUNT(*) > 1
)
ORDER BY composer, won DESC, title;
