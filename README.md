# MovieCellar Data

Quick movie facts for Bluesky. Open a fact to see its source, the exact rows behind it and the SQL that checks it.

| Fact | Primary source |
| --- | --- |
| [Pixar released three Cars movies between the two Incredibles films.](facts/cars-between-incredibles/README.md) | Pixar feature film catalog |
| [John Williams lost the Original Score Oscar to himself.](facts/williams-against-williams/README.md) | Academy Awards, 1978 ceremony |
| [Batman and The Avengers entered the National Film Registry together.](facts/batman-and-the-avengers/README.md) | Library of Congress, 2026 class |
| [Ten straight Best Picture winners made the National Film Registry. Kramer vs. Kramer didn’t.](facts/best-picture-registry-run/README.md) | Library of Congress and Academy Awards |

## Reproduce the facts

With Python 3.10 or newer, run the following from the repository root. All calculations use the committed CSV snapshots and Python’s bundled SQLite. No install, credentials or network access needed.

```sh
python stats.py check
python stats.py draft cars-between-incredibles
```

## Find the next one

Start with a dataset, then look for an overlap, gap, tie or streak. For example, this query finds composers who competed against themselves in the 1978 Original Score category. It produces John Williams with two nominations.

```sh
python stats.py explore oscars-original-score-1978 "SELECT composer, COUNT(*) AS nominations FROM records GROUP BY composer HAVING COUNT(*) > 1"
```

1. Pick a CSV from [data](data). [datasets.json](datasets.json) records the source URL, checked date, coverage, column types and row count. For new data, add a scoped snapshot and its entry together. Record the source’s reuse terms before redistributing new material.
2. Copy a folder under [facts](facts) to a new, short name. Put the calculation in `query.sql`. In `fact.json`, write the Bluesky sentence, name the dataset and record the result you checked against the original source. State any qualification that affects the claim. An “only” or “first” needs coverage of the full population it refers to.
3. Run `python stats.py build`, inspect the evidence page against the primary source, then run `python stats.py check`. Add the fact to the table above and commit. Updating reviewed numbers is an editorial decision. The check stops when a query result changes.
4. Preview with `python stats.py draft FACT-ID`. Once the reviewed commit is on a public GitHub origin, `python stats.py draft FACT-ID --github` prints the short post and a separate source reply linked to that commit. The permalink preserves the evidence even if the data is corrected later. If you correct a published fact, commit the change and link the correction to the original post.

## Reuse

MovieCellar’s analysis code is provided under the [MIT License](LICENSE-CODE). MovieCellar’s own contributions to the CSV transcriptions in `data/` are dedicated under [CC0 1.0](LICENSE-DATA). Source attribution is in [datasets.json](datasets.json). These grants cover MovieCellar’s contributions. Upstream articles, images and film assets have their own rights.
