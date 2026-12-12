WITH selected AS (
    SELECT ceremony, ceremony - ROW_NUMBER() OVER (ORDER BY ceremony) AS streak
    FROM records
    WHERE registry_class GLOB '[0-9][0-9][0-9][0-9]'
),
streaks AS (
    SELECT COUNT(*) AS winners_in_a_row, MIN(ceremony) AS first_ceremony, MAX(ceremony) AS last_ceremony
    FROM selected
    GROUP BY streak
)
SELECT s.winners_in_a_row,
       first.title AS first_winner, first.film_year AS first_film_year,
       last.title AS last_winner, last.film_year AS last_film_year,
       next.title AS next_winner, next.registry_class AS next_winner_status
FROM streaks AS s
JOIN records AS first ON first.ceremony = s.first_ceremony
JOIN records AS last ON last.ceremony = s.last_ceremony
JOIN records AS next ON next.ceremony = s.last_ceremony + 1
ORDER BY s.winners_in_a_row DESC, s.first_ceremony
LIMIT 3;
