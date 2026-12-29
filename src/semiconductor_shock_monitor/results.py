"""Show the final test beside the practice years on the dashboard."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

FINAL, PRACTICE = "Final test, 2023 to 2026", "Practice, 2020 to 2022"
FILES = {FINAL: "final_results_2023_2026.csv", PRACTICE: "practice_results_2020_2022.csv"}
PASS_MARK = 0.05
CODE_LINK = "https://github.com/thureinlinn-gif/semiconductor-shock-monitor"


def load_main_results(folder: Path) -> pd.DataFrame:
    """Return the eight-stock, three-day results for both periods."""
    parts = [pd.read_csv(folder / name).assign(period=period) for period, name in FILES.items()]
    table = pd.concat(parts)
    table = table[(table["measured"] == "eight stocks") & (table["window"] == "-1 to 1")]
    return table.assign(news=table["event_type"].str.capitalize(), move=table["average_car"] * 100)


def verdict(final: pd.DataFrame) -> str:
    """Say in one sentence which news types passed."""
    passed = final.loc[final["holm_p"] < PASS_MARK, "news"].tolist()
    if passed:
        return f"Passed the final test: {', '.join(passed)}."
    return "No type of news passed the final test."


def show_summary(folder: Path) -> None:
    """Say what was asked, what was found and how, before anything else on the page."""
    st.write("**The question:** when big chip news breaks, do chip stocks move more than the overall market explains?")
    if (folder / FILES[FINAL]).exists():
        final = load_main_results(folder).query("period == @FINAL")
        st.write(f"**The answer:** {verdict(final)} The rules were locked before the test, and it was run once.")
    with st.expander("How it works"):
        st.markdown(
            "1. **Find news events.** Count chip headlines each day and mark days with at least 3 times the usual share.\n"
            "2. **Learn what is normal.** Measure how each stock usually moves with the market.\n"
            "3. **Measure the reaction.** Compare each stock's actual move with the expected one.\n"
            "4. **Check for luck.** Repeat the same sums on thousands of sets of random days.\n"
            "5. **Test once on new years.** Practise on 2020 to 2022, lock the rules, then test on 2023 to 2026."
        )
    st.markdown(f"[See the code and full method on GitHub]({CODE_LINK})")


def show_results(folder: Path, colours: list[str]) -> None:
    """Draw the results section."""
    st.header("Did chip stocks react?")
    if not all((folder / name).exists() for name in FILES.values()):
        st.info("The final test has not been run yet.")
        return
    results = load_main_results(folder)
    final = results[results["period"] == FINAL]
    st.subheader(verdict(final))
    st.write(
        "Each dot is the average move of eight chip stocks beyond what the overall market explains, "
        "from the day before the news to the day after. A move of -1% means about $1 lost on $100."
    )
    chart = alt.Chart(results).mark_point(size=130, filled=True, opacity=1).encode(
        x=alt.X("move:Q", title="Average move beyond the market (%)", axis=alt.Axis(tickCount=6, format="+.1f")),
        y=alt.Y("news:N", title=None, axis=alt.Axis(labelLimit=200)),
        color=alt.Color("period:N", title=None, scale=alt.Scale(domain=list(FILES), range=colours),
                        legend=alt.Legend(orient="top", labelLimit=300)),
        shape=alt.Shape("period:N", title=None, scale=alt.Scale(domain=list(FILES), range=["circle", "diamond"])),
        tooltip=[
            alt.Tooltip("news:N", title="News"), alt.Tooltip("period:N", title="Period"),
            alt.Tooltip("move:Q", title="Average move (%)", format="+.2f"),
            alt.Tooltip("events:Q", title="Events"),
        ],
    ).properties(height=260)
    zero = alt.Chart(pd.DataFrame({"move": [0]})).mark_rule(color="gray").encode(x="move:Q")
    st.altair_chart(zero + chart)
    shown = pd.DataFrame({
        "News": final["news"],
        "Events": final["events"],
        "Average move": final["move"].map("{:+.2f}%".format),
        "Adjusted p-value": final["holm_p"].map("{:.2f}".format).where(final["holm_p"].notna(), "not tested"),
    })
    st.dataframe(shown, hide_index=True, width=640)
    st.caption(
        "The pass mark is an adjusted p-value below 0.05, set before the test was run. The p-value is "
        "how often random dates give an average at least this unusual, adjusted for testing four types. "
        "Not passing means no clear reaction was found. It does not prove there is none. Demand news is "
        "a comparison only. This is not a trading strategy or investment advice."
    )
