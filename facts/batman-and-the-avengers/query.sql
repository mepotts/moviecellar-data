SELECT b.title AS earlier, a.title AS later, a.selection_year,
       a.release_start_year - b.release_start_year AS years_apart
FROM records AS a JOIN records AS b ON a.selection_year = b.selection_year
WHERE a.title = 'The Avengers' AND b.title = 'Batman';
