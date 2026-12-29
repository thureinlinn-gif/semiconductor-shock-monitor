"""Check the size of the GDELT news search, then download one year at a time.

Size check only (free):  python scripts/download_headlines.py --project YOUR_PROJECT_ID
Final test size check:   python scripts/download_headlines.py --project YOUR_PROJECT_ID --final-test
Download one year:       python scripts/download_headlines.py --project YOUR_PROJECT_ID --download 2019
"""

import argparse
import csv
import gzip
from pathlib import Path

import pydata_google_auth
from google.cloud import bigquery

from semiconductor_shock_monitor.headlines import (
    COUNT_COLUMNS,
    DOWNLOAD_PATTERN,
    HEADLINE_COLUMNS,
    TEST_YEARS,
    YEARS,
    count_query,
    headline_query,
)

FOLDER = Path(__file__).parents[1] / "data" / "raw" / "gdelt"
FREE_BYTES_PER_MONTH = 2**40
GIB = 2**30


def settings(query: str, **options) -> bigquery.QueryJobConfig:
    """Attach the word list to searches that use it, plus any extra options."""
    words = [bigquery.ScalarQueryParameter("pattern", "STRING", DOWNLOAD_PATTERN)]
    return bigquery.QueryJobConfig(
        query_parameters=words if "@pattern" in query else [], use_legacy_sql=False, **options
    )


def size_in_bytes(client: bigquery.Client, query: str) -> int:
    """Ask Google how much a search would read, without running it."""
    dry_run = settings(query, dry_run=True, use_query_cache=False)
    return client.query(query, job_config=dry_run).total_bytes_processed


def save_results(client: bigquery.Client, query: str, columns: tuple[str, ...], path: Path) -> int:
    """Run one search with a hard size limit, save it, and return the number of rows."""
    limit = int(size_in_bytes(client, query) * 1.05) + 100 * 2**20
    rows = client.query(query, job_config=settings(query, maximum_bytes_billed=limit)).result()
    path.parent.mkdir(parents=True, exist_ok=True)
    unfinished = path.with_suffix(".partial")
    count = 0
    with gzip.open(unfinished, "wt", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([row[column] for column in columns])
            count += 1
    unfinished.replace(path)  # a broken download never looks like a finished one
    return count


def show_sizes(client: bigquery.Client, years: tuple[int, ...] = YEARS) -> None:
    """Print how much each year would read. Nothing is downloaded."""
    total = 0
    for year in years:
        size = sum(size_in_bytes(client, build(year)) for build in (headline_query, count_query))
        total += size
        print(f"{year}: {size / GIB:,.0f} GiB")
    print(f"Total: {total / GIB:,.0f} GiB. The free monthly limit is 1,024 GiB.")
    print("This was a size check only. Nothing was downloaded.")


def download(client: bigquery.Client, year: int) -> None:
    """Download any file for this year that is not saved yet."""
    jobs = (
        (headline_query(year), HEADLINE_COLUMNS, FOLDER / f"headlines_{year}.csv.gz"),
        (count_query(year), COUNT_COLUMNS, FOLDER / f"article_counts_{year}.csv.gz"),
    )
    jobs = [job for job in jobs if not job[2].exists()]
    if sum(size_in_bytes(client, query) for query, _, _ in jobs) > FREE_BYTES_PER_MONTH:
        raise SystemExit("This year is larger than the free monthly limit. Nothing was downloaded.")
    for query, columns, path in jobs:
        print(f"Downloading {path.name}. This can take several minutes...", flush=True)
        print(f"Saved {save_results(client, query, columns, path):,} rows to {path}")
    if not jobs:
        print(f"{year} is already saved.")


def main() -> None:
    """Sign in through the browser, then check sizes or download one year."""
    parser = argparse.ArgumentParser(description="Check or download GDELT headlines.")
    parser.add_argument("--project", required=True, help="your Google Cloud project ID")
    parser.add_argument("--download", type=int, choices=YEARS + TEST_YEARS, help="download this one year")
    parser.add_argument("--final-test", action="store_true", help="check the size of the test years")
    options = parser.parse_args()

    login, _ = pydata_google_auth.default(["https://www.googleapis.com/auth/bigquery"])
    client = bigquery.Client(project=options.project, credentials=login)
    if options.download:
        download(client, options.download)
    else:
        show_sizes(client, TEST_YEARS if options.final_test else YEARS)


if __name__ == "__main__":
    main()
