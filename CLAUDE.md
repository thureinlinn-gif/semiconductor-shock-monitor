# Semiconductor Supply-Chain Shock Monitor

Instructions for Claude Code. Read this whole file before doing anything.
Full study rules are in `study-design.md`. They are a proposal until I say they are locked.

## Rules that must never be broken
1. **Do not download, open or search for news or prices from 2023 onward until I say "the rules are locked".** That period is the final test, and seeing it early would spoil it.
2. **Returns never choose a rule.** Do not calculate real event returns before the lock, not even for 2020 to 2022. Build the maths on invented prices first.
3. After the lock, bug fixes are allowed and logged. Rule changes are not.
4. Spend $0. Never turn on Google Cloud billing. Run a BigQuery dry run and show me the size before every real query.
5. Never put passwords, API keys or my email address in code or any project file. Use a `.env` file listed in `.gitignore`. My email may appear only as the author of my Git commits.
6. Make no profit claims, and label invented numbers as invented.

## How to teach me
I am a beginner in finance. Explain each new term in plain English before you use it, with a small $100 example when it helps. Do one step at a time, then stop and let me ask questions.

## Two focuses
1. **The study:** do chip stocks react to geopolitical news?
2. **The globe:** an interactive 3D map of chip plants and news. Live news may be added only after the final test (step 10) has been run.

## Build order
This order replaces the weekly milestones further down where they differ.

Current step: 10 (update this line when a step is done)

1. Set up the folder layout, pinned dependencies, Git and one tiny test.
2. Show a hand-made list of chip sites on a world map in Streamlit.
3. Build the event-study maths on invented prices with a planted -5% shock, and recover it.
4. Download daily prices for 2 Jan 2019 to 31 Dec 2022 only: TSM, NVDA, ASML, AMD, INTC, MU, AMAT, LRCX, SPY, SOXX, RSP.
5. Download GDELT headlines for 23 Sep 2019 to 31 Dec 2022 only. Dry run first, one year at a time, saved locally.
   - 5b. While step 5 downloads: show the latest available satellite image of each chip site, with a before-and-after slider. For illustration only; never used in the study.
6. Sort headlines with keyword rules. Claude labels 350 with dates and prices hidden, and I check 5 of them without seeing its answers.
7. Turn bursts of headlines into dated events.
8. **Lock the rules** by committing them to Git. Only I decide when this happens.
9. Rehearse the full study on 2020 to 2022 to find bugs.
10. Download the test period, run once, and report everything.
11. Finish the dashboard and README.
12. Extras: the prediction check in `study-design.md`, a machine-learning classifier, supplier links from filings.

---

## Shared Context

### About me
- Computer Science major, Finance minor (LeBow), Drexel University, Class of 2029
- Interests: geopolitics as a market signal, NLP/ML, data pipelines, quantitative finance, computational cognitive science
- Prior experience to build on: RAG chatbot (Azure AI Search + Azure OpenAI, groundedness checks, citations), ETL pipeline in R & SQL, Next.js/React/MongoDB, Go & Python simulation, PyTorch/Hugging Face research

### Constraints
- **$0 budget**: free data sources, free tiers, local compute or Google Colab only
- No paid APIs, no paid data vendors
- Must run on a laptop

### Standards (apply to all projects)
1. **Defensibility**: every claim in the README must be something I can explain under interview questioning. No "profitable strategy" claims without trading costs and out-of-sample proof.
2. **Baselines first**: always compare against a naive baseline (zero-change, expanding mean, buy-and-hold, random).
3. **Out-of-sample testing**: tune on one time period, evaluate on a later, untouched period. No look-ahead bias.
4. **Honest limitations**: the README includes a "What didn't work" and "Limitations" section.
5. **Reproducible**: one command to set up, one command to run. Pin dependencies.
6. **Tested**: `pytest` for Python, GoogleTest or Catch2 for C++. Test the core logic, not just the happy path.
7. **Readable over clever**: clear names, small functions, docstrings on public functions.

### How I want Claude Code to work with me
- Explain *why* before writing large chunks of code; I want to understand and defend every design choice.
- Build incrementally: smallest working version first, then extend.
- Before adding a dependency, say what it does and whether a standard-library option exists.
- When results look surprisingly good, suspect a bug (leakage, look-ahead, survivorship bias) before celebrating.
- Point out finance concepts I should study when they come up (I'm learning).

### Default repo layout
```
project-name/
├── README.md            # problem, method, results chart, limitations, how to run
├── CLAUDE.md            # this shared context + the project section
├── pyproject.toml       # or requirements.txt, pinned
├── data/
│   ├── raw/             # gitignored, downloaded by scripts
│   └── processed/       # gitignored
├── src/project_name/    # package code
├── notebooks/           # exploration only, never the source of truth
├── tests/
├── outputs/             # charts, metrics.json, reports
└── scripts/             # download_data.py, run_pipeline.py
```

---

## Project 1 (Flagship): Semiconductor Supply-Chain Shock Monitor

### Question
When geopolitical events hit the semiconductor supply chain (export controls, Taiwan Strait tension, fab disruptions, sanctions), how do semiconductor stocks react beyond the overall market, and do different event types produce different reactions?

### Free data
| Source | What | Notes |
|---|---|---|
| GDELT | Global news events and articles | Free; filter by keywords and themes |
| SEC EDGAR | 10-K / 10-Q filings, company metadata | Free API; requires a User-Agent header with your email |
| Yahoo Finance (`yfinance`) or Stooq | Daily prices | Unofficial / free; cache locally |
| FRED | Market and macro series | Free API key |

**Universe (start small):** TSM, NVDA, ASML, AMD, INTC, MU, AMAT, LRCX, plus a benchmark (SPY) and a sector ETF (SOXX).

### Method
1. **Ingest** news events from GDELT for chip-related keywords; store as a tidy table (date, source, headline, entities).
2. **Classify** events into types (export restriction, supply disruption, military tension, subsidy/policy, demand news) — start with keyword rules, then try a small zero-shot or fine-tuned classifier and compare.
3. **Event study:**
   - Estimate each stock's normal relationship to the market (market model) on a pre-event window.
   - Compute **abnormal returns** = actual return minus expected return, then cumulative abnormal returns (CAR) over windows like [-1, +1] and [0, +5] days.
   - Test significance; handle overlapping events.
4. **Supply-chain map (stretch):** extract supplier/customer and geographic exposure mentions from 10-K risk factors; test whether more exposed firms react more.
5. **Evaluate honestly:** compare against random-date placebo events.

### Concepts to learn along the way
Event study, abnormal return, market model / beta, CAR, statistical significance, placebo test, look-ahead bias.

### Milestones
- **Week 1:** Data ingestion for prices and GDELT; cached locally; basic tests.
- **Week 2:** Event classification v1 (keyword rules) + event study for one event type.
- **Week 3:** All event types, placebo test, charts, README with results and limitations.
- **Stretch:** NLP classifier vs. rules comparison; 10-K exposure mapping; simple Streamlit dashboard (free Community Cloud hosting).
