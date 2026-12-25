"""Run the download script against a fake Google, so no real search ever runs here."""

import gzip
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "download_headlines.py"
spec = importlib.util.spec_from_file_location("download_headlines", SCRIPT)
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)


class FakeGoogle:
    """Counts real searches and returns one INVENTED row for each."""

    def __init__(self, size):
        self.size = size
        self.size_limits = []

    def query(self, query, job_config):
        if job_config.dry_run:
            return SimpleNamespace(total_bytes_processed=self.size)
        self.size_limits.append(job_config.maximum_bytes_billed)
        row = dict.fromkeys(script.HEADLINE_COLUMNS + script.COUNT_COLUMNS, "invented")
        return SimpleNamespace(result=lambda: [row])


def test_size_check_never_runs_a_real_search(capsys):
    google = FakeGoogle(size=2**30)
    script.show_sizes(google)
    assert google.size_limits == []
    assert "Total: 8 GiB" in capsys.readouterr().out


def test_download_saves_both_files_once_with_a_size_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(script, "FOLDER", tmp_path)
    google = FakeGoogle(size=2**30)
    script.download(google, 2019)
    script.download(google, 2019)
    assert len(google.size_limits) == 2
    assert all(2**30 < limit < 1.2 * 2**30 for limit in google.size_limits)
    names = sorted(path.name for path in tmp_path.iterdir())
    assert names == ["article_counts_2019.csv.gz", "headlines_2019.csv.gz"]
    with gzip.open(tmp_path / "headlines_2019.csv.gz", "rt") as file:
        assert file.readline().strip() == "seen_at_utc,site,url,headline"


def test_year_over_the_free_limit_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(script, "FOLDER", tmp_path)
    google = FakeGoogle(size=2**40)
    with pytest.raises(SystemExit, match="free monthly limit"):
        script.download(google, 2020)
    assert google.size_limits == []
