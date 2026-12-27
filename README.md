# Semiconductor Supply-Chain Shock Monitor

When geopolitical news hits the chip supply chain, do chip stocks move beyond the overall market, and does the type of news matter?

**Status: in progress. There are no real results yet.** The event-study maths and the headline rules have been tested only on invented examples. The proposed study rules are in [study-design.md](study-design.md).

## Method in brief

1. Find dated news events from headlines.
2. Learn how each stock normally moves with the market, using days before the event.
3. Measure how far the actual return was from that expectation.
4. Compare the result with randomly chosen dates.

Rules are set on 2020 to 2022 news, locked, and then tested once on later data.

## Progress

- [x] World map of chip sites, with a before-and-after satellite slider for each
- [x] Event-study maths, tested by finding a -5% shock planted in invented prices
- [x] Daily prices for 2019 to 2022
- [x] News headlines for 2019 to 2022, about 517,000 of them
- [ ] Headline rules checked against 350 AI-labelled headlines (four of five types meet the 80% target; demand news reached 75% on new headlines; my own check did not confirm the labels)
- [x] News bursts turned into 129 dated events for 2020 to 2022
- [x] Full study code and five of six double-checks, tested on invented prices only (the earnings-date check is not built yet)
- [ ] Rules locked, then tested once on 2023 to 2026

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
.\.venv\Scripts\python.exe scripts\download_headlines.py --project YOUR_PROJECT_ID   # size check only
.\.venv\Scripts\python.exe -m streamlit run src\semiconductor_shock_monitor\label_page.py   # label headlines
.\.venv\Scripts\python.exe scripts\find_events.py                    # build the event list
.\.venv\Scripts\python.exe scripts\rehearse_on_invented_prices.py       # full study, invented prices
.\.venv\Scripts\python.exe scripts\rehearse_real_dates.py                # real event dates, invented prices
.\.venv\Scripts\python.exe scripts\lock_rules.py                         # lock the rules, once
.\.venv\Scripts\python.exe scripts\run_practice_study.py                 # real 2020 to 2022 prices, only after the lock
.\.venv\Scripts\python.exe scripts\score_labels.py                   # score the rules
```

In Git Bash, use `/` instead of `\`.

## Limitations so far

- The map is a hand-made selection with approximate locations.
- Satellite images are recent, mostly clear ones, not live. They cannot show how many chips a plant makes, and play no part in the study.
- GDELT has gaps. The proposed rules leave out 39 trading days, mostly in October and November 2020.
- Keyword rules miss some headlines and mislabel others. The labels used to measure this came from an AI (Claude), not a person. No person has confirmed them: my own check of 5 headlines agreed on 0 of the 3 I was sure about, and I seem to have misread the categories.
- Some events are mistakes. About 5 of the 129 clearly are, by an AI review. One military tension event is a helicopter crash.
- The longer window, [0, +5], keeps only 27 events, probably too few to test each type.
- Demand news is the weakest type, at 75% correct on new headlines.
- The eight stocks are large survivors chosen with hindsight, so they do not represent the whole industry.
- Yahoo Finance prices come through an unofficial free tool and may contain errors.
- An event study measures reactions. It is not a trading strategy.

## What didn't work

- The first demand news rule was right only 35% of the time, because it mistook adverts for market reports for news. Rejecting headlines with the word "market" raised that to 75% on new headlines, still below the 80% target.
- The first plan skipped the days around every earlier event when learning normal behaviour. That left too few days for 106 of 129 events, so now only the event days themselves are skipped.
- The first event list had 13 clear mistakes out of 132, by an AI review. Shared word mix-ups were fixed.
- My first attempt at labelling headlines by hand was unreliable, so AI labels are used instead.
