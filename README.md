# Semiconductor Supply-Chain Shock Monitor

When geopolitical news hits the chip supply chain, do chip stocks move beyond the overall market, and does the type of news matter?

**Answer: no clear reaction was found.** In a one-time test on January 2023 to November 2026, no type of news moved eight chip stocks more than random dates would. The rules were written down and locked first, on 27 December 2026. They are in [study-design.md](study-design.md), and everything decided later is in [CHANGES_AFTER_LOCK.md](CHANGES_AFTER_LOCK.md).

[![How it works](https://www.gitskins.com/api/badge/diagram?repo=thureinlinn-gif/semiconductor-shock-monitor)](https://www.gitskins.com/thureinlinn-gif/semiconductor-shock-monitor)

## Results

Each number is the average move of eight chip stocks beyond what the market explains, from the day before the event to the day after.

| News type | Practice, 2020 to 2022 | Final test, 2023 to 2026 | Final events | Final p-value after allowing for four tests |
| --- | --- | --- | --- | --- |
| Export restriction | -1.6% | -0.3% | 33 | 1.00 |
| Military tension | +0.2% | +0.1% | 25 | 1.00 |
| Subsidy or policy | -0.1% | +0.5% | 20 | 1.00 |
| Supply disruption | -0.6% | -1.2% | 19 | 0.18 |
| Demand news (comparison only) | -0.7% | -0.2% | 41 | not tested |

- **The practice pattern did not repeat.** Export restrictions looked important in practice (p = 0.03), then faded to almost nothing on new data. This is why the final test was kept separate.
- **Supply disruption came closest, but did not pass.** It passed in only 1 of the 12 double-checks that could run (random days away from events, p = 0.03). It also had larger moves than usual in either direction (p = 0.04), a secondary test not adjusted for testing several types.
- **The types do not clearly differ from each other** (p = 0.29).
- **The longer window, [0, +5], gave no answer.** No type had the 10 events it needed.
- **"Not found" is not "does not exist".** With 19 to 33 events per type, moves of about 1% to 2% could be missed.

## Method in brief

1. Find dated news events from headlines.
2. Learn how each stock normally moves with the market, using days before the event.
3. Measure how far the actual return was from that expectation.
4. Compare the result with randomly chosen dates.

Rules are set on 2020 to 2022 news, locked, and then tested once on later data.

## Progress

- [x] Interactive globe of 38 chip sites with a news event list for 2020 to November 2026, plus before-and-after satellite photos when you click a site
- [x] Event-study maths, tested by finding a -5% shock planted in invented prices
- [x] Daily prices for 2019 to 8 December 2026
- [x] News headlines for September 2019 to November 2026, about 1.4 million of them
- [ ] Headline rules checked against 350 machine-labelled headlines (four of five types meet the 80% target; demand news reached 75% on new headlines; my own check did not confirm the labels)
- [x] News bursts turned into 129 dated events for 2020 to 2022
- [x] Full study code and all six double-checks, tested on invented prices first
- [x] Rules locked, then a practice run on 2020 to 2022
- [x] One final test on 2023 to November 2026
- [ ] Dashboard online
- [ ] Extra prediction check

## Set up

Needs Python 3.11. In PowerShell, from this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt -e ".[dev]"
```

## Run

```powershell
.\.venv\Scripts\python.exe -m pytest                                   # tests
.\.venv\Scripts\python.exe scripts\demo_planted_shock.py               # maths on invented prices
.\.venv\Scripts\python.exe scripts\download_prices.py                  # 2019 to 2022 prices
.\.venv\Scripts\python.exe -m streamlit run src\semiconductor_shock_monitor\dashboard.py
.\.venv\Scripts\python.exe scripts\choose_site_photos.py              # newer photos for the globe
.\.venv\Scripts\python.exe scripts\download_headlines.py --project YOUR_PROJECT_ID   # size check only
.\.venv\Scripts\python.exe -m streamlit run src\semiconductor_shock_monitor\label_page.py   # label headlines
.\.venv\Scripts\python.exe scripts\find_events.py                    # build the event list
.\.venv\Scripts\python.exe scripts\rehearse_on_invented_prices.py       # full study, invented prices
.\.venv\Scripts\python.exe scripts\rehearse_real_dates.py                # real event dates, invented prices
.\.venv\Scripts\python.exe scripts\lock_rules.py                         # lock the rules, once
.\.venv\Scripts\python.exe scripts\run_practice_study.py                 # real 2020 to 2022 prices, only after the lock
.\.venv\Scripts\python.exe scripts\download_final_prices.py           # 2019 to 2026 prices
.\.venv\Scripts\python.exe scripts\download_earnings_dates.py         # company report dates
.\.venv\Scripts\python.exe scripts\run_final_test.py --rehearse       # final test with invented prices
.\.venv\Scripts\python.exe scripts\recheck_final_test.py              # recalculate the final averages separately
.\.venv\Scripts\python.exe scripts\score_labels.py                   # score the rules
```

In Git Bash, use `/` instead of `\`.

## Limitations

- The globe is a hand-made selection with approximate locations. It is not live, and it needs internet access for its map.
- Satellite images are recent, mostly clear ones, not live. They cannot show how many chips a plant makes, and play no part in the study.
- GDELT has gaps. The rules leave out 39 trading days in 2019 to 2022, mostly in October and November 2020, and 23 in the test period.
- Keyword rules miss some headlines and mislabel others. The labels used to measure this were made by an automated tool, not a person. No person has confirmed them: my own check of 5 headlines agreed on 0 of the 3 I was sure about, and I seem to have misread the categories.
- Some events are mistakes. About 5 of the 129 clearly are, by an automated review. One military tension event is a helicopter crash. The 194 test-period events have not been reviewed.
- The test period was not truly unseen. Its big chip headlines were public knowledge when the rules were written.
- Demand news is the weakest type, at 75% correct on new headlines.
- The eight stocks are large survivors chosen with hindsight, so they do not represent the whole industry.
- Yahoo Finance prices come through an unofficial free tool and may contain errors.
- An event study measures reactions. It is not a trading strategy.

## What didn't work

- The export restriction result from the practice years did not hold up in the final test.
- The first demand news rule was right only 35% of the time, because it mistook adverts for market reports for news. Rejecting headlines with the word "market" raised that to 75% on new headlines, still below the 80% target.
- The first plan skipped the days around every earlier event when learning normal behaviour. That left too few days for 106 of 129 events, so now only the event days themselves are skipped.
- The first event list had 13 clear mistakes out of 132, by an automated review. Shared word mix-ups were fixed.
- My first attempt at labelling headlines by hand was unreliable, so machine-made labels are used instead.
