"""Build the BigQuery searches for GDELT news. Test-period years need the rules lock."""

from datetime import date, timedelta

from semiconductor_shock_monitor.keyword_rules import CHIP_WORDS, TAIWAN_WORDS, word_pattern
from semiconductor_shock_monitor.rules_lock import changed_since_lock
from semiconductor_shock_monitor.study_dates import NEWS_START, TEST_END, TEST_PERIOD_START

TABLE = "gdelt-bq.gdeltv2.gkg_partitioned"
YEARS = tuple(range(NEWS_START.year, TEST_PERIOD_START.year))
TEST_YEARS = tuple(range(TEST_PERIOD_START.year, TEST_END.year + 1))
HEADLINE_COLUMNS = ("seen_at_utc", "site", "url", "headline")
COUNT_COLUMNS = ("seen_at_utc", "english_articles")

# Wider than the study rules on purpose, so word lists can change without downloading again.
DOWNLOAD_PATTERN = word_pattern(CHIP_WORDS + TAIWAN_WORDS)


def date_range(year: int) -> tuple[date, date]:
    """Return the first day to include and the first day to leave out."""
    if year not in YEARS + TEST_YEARS:
        raise ValueError(f"Only {YEARS[0]} to {TEST_YEARS[-1]} are part of the study.")
    if year in TEST_YEARS:
        changed_since_lock()  # refuses if the rules are not locked
    return max(date(year, 1, 1), NEWS_START), min(date(year + 1, 1, 1), TEST_END + timedelta(days=1))


def english_articles_in(year: int) -> str:
    """Return the shared part of both searches: which table, which dates, English only."""
    start, end = date_range(year)
    return f"""FROM `{TABLE}`
WHERE _PARTITIONTIME >= TIMESTAMP('{start}') AND _PARTITIONTIME < TIMESTAMP('{end}')
  AND DATE >= {start:%Y%m%d}000000 AND DATE < {end:%Y%m%d}000000
  AND IFNULL(TranslationInfo, '') = ''"""


def headline_query(year: int) -> str:
    """Return the search for headlines about chips or Taiwan. @pattern holds the word list."""
    title = "REGEXP_EXTRACT(Extras, r'<PAGE_TITLE>(.*?)</PAGE_TITLE>')"
    return f"""SELECT DATE AS seen_at_utc, SourceCommonName AS site,
  DocumentIdentifier AS url, {title} AS headline
{english_articles_in(year)}
  AND REGEXP_CONTAINS({title}, @pattern)"""


def count_query(year: int) -> str:
    """Return the search that counts all English articles in each 15-minute batch."""
    return f"""SELECT DATE AS seen_at_utc, COUNT(*) AS english_articles
{english_articles_in(year)}
GROUP BY seen_at_utc"""
