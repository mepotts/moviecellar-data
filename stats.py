"""Build, check and explore the movie fact bank. Python standard library only."""

import argparse
import csv
import json
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_records(db, dataset, meta):
    columns = meta["columns"]
    if not all(re.fullmatch(r"[a-z][a-z0-9_]*", k) and t in ("TEXT", "INTEGER")
               for k, t in columns.items()):
        raise ValueError(f"Invalid schema for {dataset}")
    schema = ", ".join(f'"{name}" {kind} NOT NULL' for name, kind in columns.items())
    db.execute(f"CREATE TABLE records ({schema})")
    with (ROOT / "data" / f"{dataset}.csv").open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source)
        if next(reader, None) != list(columns):
            raise ValueError(f"CSV header does not match the schema for {dataset}")
        count = 0
        for line, row in enumerate(reader, 2):
            if len(row) != len(columns) or not all(cell.strip() for cell in row):
                raise ValueError(f"{dataset}, line {line}: invalid row")
            values = [int(v) if kind == "INTEGER" else v for v, kind in zip(row, columns.values())]
            db.execute(f"INSERT INTO records VALUES ({', '.join('?' for _ in values)})", values)
            count += 1
        if count != meta["rows"]:
            raise ValueError(f"{dataset}: expected {meta['rows']} rows, found {count}")
    db.execute("PRAGMA query_only = ON")


def result(dataset, meta, sql):
    with closing(sqlite3.connect(":memory:")) as db:
        csv_records(db, dataset, meta)
        cursor = db.execute(sql)
        if cursor.description is None:
            raise ValueError("Query must return a table")
        return [col[0] for col in cursor.description], [list(row) for row in cursor]


def evidence(folder, datasets):
    fact = read_json(folder / "fact.json")
    dataset = fact["dataset"]
    meta = datasets[dataset]
    if urlparse(meta["url"]).scheme != "https" or not meta["scope"].strip():
        raise ValueError(f"{dataset}: missing source or coverage")
    post = fact["post"]
    if not post.strip() or len(post) > 300:
        raise ValueError(f"{folder.name}: use 1 to 300 characters for a draft")
    headers, rows = result(dataset, meta, (folder / "query.sql").read_text(encoding="utf-8"))
    if not rows or rows != fact["expected"]:
        raise ValueError(f"{folder.name}: calculated rows differ from reviewed evidence: {rows!r}")
    def md_row(cells):
        return "| " + " | ".join(str(c).replace("|", r"\|") for c in cells) + " |"
    table = "\n".join([md_row(headers), md_row(["---"] * len(headers)), *map(md_row, rows)])
    page = (
        f"# {post}\n\n{table}\n\n{fact['method']}\n\n"
        f"**Coverage.** {meta['scope']}\n\n"
        f"[Source]({meta['url']}) · [Source rows](../../data/{dataset}.csv) · [SQL](query.sql)\n\n"
        f"{meta['source']}. Checked {meta['checked']}.\n"
    )
    return post, page


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=True).stdout.strip()


def draft(folder, post, public_link):
    if not public_link:
        print(f"{post}\n\nEvidence: {folder / 'README.md'}")
        return
    if git("status", "--porcelain"):
        raise ValueError("Commit changes before generating a GitHub permalink")
    if "origin" not in git("remote").splitlines():
        raise ValueError("No GitHub origin yet. Omit --github for a local preview.")
    remote = git("remote", "get-url", "origin")
    match = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+/[\w.-]+)", remote)
    if not match:
        raise ValueError("Set origin to the published GitHub repository")
    head = git("rev-parse", "HEAD")
    repo = match.group(1).removesuffix(".git")
    path = f"facts/{folder.name}/README.md"
    try:
        with urlopen(f"https://raw.githubusercontent.com/{repo}/{head}/{path}", timeout=10) as response:
            published = response.read().decode("utf-8")
    except URLError as err:
        raise ValueError(f"Cannot verify the public evidence for this commit ({err.reason}). "
                         "Omit --github for a local preview.") from err
    if published.splitlines() != (folder / "README.md").read_text(encoding="utf-8").splitlines():
        raise ValueError("Published evidence does not match the local copy")
    print(f"{post}\n\nSource reply: https://github.com/{repo}/blob/{head}/{path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    commands.add_parser("build")
    preview = commands.add_parser("draft")
    preview.add_argument("id")
    preview.add_argument("--github", action="store_true", help="print a commit-pinned source reply")
    explore = commands.add_parser("explore")
    explore.add_argument("dataset")
    explore.add_argument("sql", help="SQL query against the records table")
    args = parser.parse_args()
    datasets = read_json(ROOT / "datasets.json")
    if args.command == "explore":
        headers, rows = result(args.dataset, datasets[args.dataset], args.sql)
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)
        return
    folders = sorted(p for p in (ROOT / "facts").iterdir() if p.is_dir())
    if args.command == "draft":
        folders = [p for p in folders if p.name == args.id]
    if not folders:
        parser.error("No matching facts")
    pages = [(p, *evidence(p, datasets)) for p in folders]
    for folder, post, page in pages:
        path = folder / "README.md"
        if args.command == "build":
            path.write_text(page, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != page:
            raise ValueError(f"{folder.name}: stale evidence page. Run build and review the change.")
        if args.command == "draft":
            draft(folder, post, args.github)
    if args.command != "draft":
        print(f"{args.command}: {len(pages)} facts verified")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, sqlite3.Error, subprocess.CalledProcessError) as err:
        sys.exit(f"Error: {err}")
