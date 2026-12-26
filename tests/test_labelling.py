"""Every headline here is INVENTED."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from semiconductor_shock_monitor import label_page, labelling
from semiconductor_shock_monitor.labelling import (
    EVENT_TYPES, NO_TYPE, NOT_SURE, clean_headline, draw_sample, load_hand_labels,
    agreement, save_hand_labels, score, story_key,
)

EXAMPLES = (
    "export controls on chips", "warships near Taiwan", "chip shortage", "chip subsidy",
    "chip demand", "Nvidia opens an office",
)


def invented_headlines(copies=120):
    return pd.Series([f"Story {n} {text}" for text in EXAMPLES for n in range(copies)])


def test_web_codes_and_spaces_are_cleaned():
    assert clean_headline(" AT&amp;T  buys\nchips ") == "AT&T buys chips"


def test_copies_with_different_endings_share_a_key():
    story = "Invented chipmaker says its new factory will open early next year"
    assert story_key(story + " - Site A") == story_key(story.upper() + " | Site B")


def test_sample_has_the_planned_sizes_and_is_repeatable():
    sample = draw_sample(invented_headlines())
    counts = sample["rule_guess"].value_counts()
    assert all(counts[event_type] == 50 for event_type in EVENT_TYPES)
    assert counts[NO_TYPE] == 100
    assert sample["headline"].is_unique
    pd.testing.assert_frame_equal(sample, draw_sample(invented_headlines()))


def test_too_few_headlines_is_an_error():
    with pytest.raises(ValueError, match="Only 10"):
        draw_sample(invented_headlines(copies=10))


def test_labels_survive_saving_and_loading(tmp_path):
    path = tmp_path / "labels.csv"
    assert load_hand_labels(path) == {}
    save_hand_labels({7: "tariff", 2: NO_TYPE}, path)
    assert list(load_hand_labels(path).items()) == [(7, "tariff"), (2, NO_TYPE)]


def test_saving_waits_when_windows_briefly_blocks_the_file(tmp_path, monkeypatch):
    path, real_replace, tries = tmp_path / "labels.csv", Path.replace, []

    def blocked_twice(self, target):
        tries.append(1)
        if len(tries) < 3:
            raise PermissionError("invented block")
        return real_replace(self, target)

    monkeypatch.setattr(Path, "replace", blocked_twice)
    monkeypatch.setattr(labelling, "SECONDS_BETWEEN_ATTEMPTS", 0)
    save_hand_labels({1: "tariff"}, path)
    assert load_hand_labels(path) == {1: "tariff"}


def test_a_block_that_never_ends_keeps_the_old_answers(tmp_path, monkeypatch):
    path = tmp_path / "labels.csv"
    save_hand_labels({1: "tariff"}, path)

    def always_blocked(self, target):
        raise PermissionError("invented block")

    monkeypatch.setattr(Path, "replace", always_blocked)
    monkeypatch.setattr(labelling, "SECONDS_BETWEEN_ATTEMPTS", 0)
    with pytest.raises(PermissionError):
        save_hand_labels({1: "tariff", 2: NO_TYPE}, path)
    assert load_hand_labels(path) == {1: "tariff"}


def test_score_leaves_out_not_sure():
    guesses = pd.DataFrame({"id": [1, 2, 3], "rule_guess": ["demand news"] * 3})
    result = score(guesses, {1: "demand news", 2: NO_TYPE, 3: NOT_SURE}).set_index("rule_guess")
    assert result.loc["demand news"].tolist() == [2, 1, 50, 1]


def test_page_saves_moves_on_and_undoes(tmp_path, monkeypatch):
    page, answers = open_page(tmp_path, monkeypatch, min_seconds=0)
    page.button(key="tariff").click().run()
    assert load_hand_labels(answers) == {1: "tariff"}
    page.button(key=NO_TYPE).click().run()
    assert "All done" in page.success[0].value
    page.button[0].click().run()  # only the undo button is left
    assert load_hand_labels(answers) == {1: "tariff"}


def test_a_double_press_does_not_answer_the_next_headline(tmp_path, monkeypatch):
    page, answers = open_page(tmp_path, monkeypatch, min_seconds=60)
    page.button(key="tariff").click().run()
    page.button(key="tariff").click().run()
    assert load_hand_labels(answers) == {1: "tariff"}


def test_page_shows_only_the_check_headlines(tmp_path, monkeypatch):
    page, answers = open_page(tmp_path, monkeypatch, min_seconds=0, first_id=2)
    page.button(key="tariff").click().run()
    assert load_hand_labels(answers) == {2: "tariff"}
    assert "All done" in page.success[0].value


def test_agreement_leaves_out_not_sure_and_unshared_headlines():
    first = {1: "tariff", 2: NO_TYPE, 3: NOT_SURE, 4: "tariff"}
    second = {1: "tariff", 2: "tariff", 3: "tariff"}
    assert agreement(first, second) == (1, 2)


def open_page(tmp_path, monkeypatch, min_seconds, first_id=1):
    headlines, answers = tmp_path / "headlines.csv", tmp_path / "answers.csv"
    pd.DataFrame({"id": [1, 2], "headline": ["First <b>", "Second"]}).to_csv(headlines, index=False)
    monkeypatch.setattr(labelling, "HEADLINES_FILE", headlines)
    monkeypatch.setattr(labelling, "MIN_SECONDS_PER_HEADLINE", min_seconds)
    monkeypatch.setattr(labelling, "FIRST_CHECK_ID", first_id)
    monkeypatch.setattr(labelling.load_hand_labels, "__defaults__", (answers,))
    monkeypatch.setattr(labelling.save_hand_labels, "__defaults__", (answers,))
    page = AppTest.from_file(label_page.__file__, default_timeout=20).run()
    assert not page.exception
    return page, answers
