# MovieCellar Data

Python 3.10+ with the standard library. Each CSV has provenance and a schema in datasets.json. Each fact contains a reviewed claim, expected rows and a SQL query. Run `python stats.py check` to reproduce every fact. After an intentional edit run `python stats.py build`, read the diff and commit the source, query and evidence page together. Drafts are local text. Publishing the repo or posting to Bluesky requires explicit owner approval.
