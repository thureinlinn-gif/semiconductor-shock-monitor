"""Hand-labelling page. Run with: streamlit run src/semiconductor_shock_monitor/label_page.py"""

import html
import time

import pandas as pd
import streamlit as st

from semiconductor_shock_monitor.labelling import (
    ANSWERS,
    FIRST_CHECK_ID,
    HEADLINES_FILE,
    MIN_SECONDS_PER_HEADLINE,
    load_hand_labels,
    save_hand_labels,
)

GUIDE = """
Choose what the headline is **really about**, even if a keyword points elsewhere.

- **Export restriction**: a government limits, or stops limiting, sales of chips or chip technology.
- **Military tension**: military threats, drills or movements around Taiwan.
- **Supply disruption**: chip production or supply is hurt, or recovers. Examples: shortage, fire, earthquake.
- **Subsidy or policy**: government money or support for the chip industry.
- **Demand news**: how much chip companies are selling or expect to sell. Adverts for market research reports are "none of these".
- **Tariff**: a tax on imported chips.
- **None of these**: everything else, including potato chips.
- **Not sure**: the headline alone does not tell you. These are left out of the score.

If two types fit, choose the one higher in this list. Do not look the story up.
"""


def record(headline_id: int, answer: str) -> None:
    """Save one answer straight away, so closing the page loses nothing."""
    if time.monotonic() - st.session_state.get("last_saved", float("-inf")) < MIN_SECONDS_PER_HEADLINE:
        st.toast("That was very quick, so it was not saved. Please answer again.")
        return
    save(load_hand_labels() | {headline_id: answer})
    st.session_state["last_saved"] = time.monotonic()


def save(labels: dict[int, str]) -> None:
    """Save the answers, or show a clear message if Windows keeps refusing."""
    try:
        save_hand_labels(labels)
    except PermissionError:
        st.toast("Not saved: another program is using the file. Close it, then answer again.")


def undo() -> None:
    """Remove the most recent answer, so that headline is shown again."""
    labels = load_hand_labels()
    labels.popitem()
    save(labels)


def main() -> None:
    """Show one unlabelled headline at a time."""
    st.set_page_config(page_title="Label headlines")
    st.title("What is this headline about?")
    if not HEADLINES_FILE.exists():
        st.error("Run scripts/draw_headlines_to_label.py first.")
        return
    headlines = pd.read_csv(HEADLINES_FILE).query("id >= @FIRST_CHECK_ID")
    labels = load_hand_labels()
    waiting = headlines[~headlines["id"].isin(labels)]
    done = len(headlines) - len(waiting)
    st.progress(done / len(headlines), text=f"{done} of {len(headlines)} done")

    if waiting.empty:
        st.success("All done. Now run scripts/score_labels.py.")
    else:
        current = waiting.iloc[0]
        # Shown as plain text, so symbols in a headline cannot change the page.
        text = html.escape(current["headline"])
        st.html(f'<p style="font-size:1.6rem; min-height:6rem">{text}</p>')
        columns = st.columns(2)
        for number, answer in enumerate(ANSWERS, start=1):
            columns[(number - 1) % 2].button(
                answer.capitalize(),
                key=answer,
                shortcut=str(number),
                width="stretch",
                on_click=record,
                args=(int(current["id"]), answer),
            )
    st.button("Undo last answer", disabled=done == 0, on_click=undo)
    with st.expander("What each choice means", expanded=True):
        st.markdown(GUIDE)


if __name__ == "__main__":
    main()
