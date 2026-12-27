# Semiconductor shock study design

Dec 25, 2026 · @Linn

The study asks whether chip stocks move beyond the overall market when geopolitical news hits, and whether the type of news matters. Rules are tuned on news from 2020 to 2022, locked, then tested once on 2023 to November 2026.

Every number or word list marked **Guess** is a starting value with no evidence behind it yet. Guesses can change until the lock, and never after.

## Questions for Linn

Each has a default, so work can continue without an answer. Only the first changes which data gets pulled.

1. **Is the end of 2022 the right split?** Default: yes. Reasons are under Study dates.
2. **Where do chip tariffs go?** The project brief does not say. Default: record them separately, outside the five types. A tariff is a cost and a subsidy is a benefit, so mixing them would cancel out.
3. **Is demand news a shock or a comparison?** Default: a comparison. It is not geopolitical, but it shows how large an ordinary chip-news move is.
4. **Do eased restrictions count?** Default: tag them and report them separately. A lifted ban should push prices the opposite way from a new one.

## Study dates

Tuning events run from 2 January 2020 to 15 December 2022. Test events run from 3 January 2023 to 30 November 2026. All of these dates are proposals.

*Chart: Rules are tuned on three years and tested on the next four (study dates · tuning, test and the 2025 data gap)*

News warm-up\
Tuning events\
Test events\
Missing news data

- **Why not earlier.** The rules read headlines, and GDELT’s news graph [only includes headlines from 22 September 2019](https://blog.gdeltproject.org/gkg-2-0-now-includes-page-titles/). Spotting a spike also needs 60 earlier trading days, so events start in January 2020.
- **Why split at the end of 2022.** Tuning then includes the 2020 Huawei rules, the 2021 chip shortage, the August 2022 Taiwan drills and CHIPS Act, and the October 2022 export controls. Each geopolitical type has at least one well-known case to check the rules on.
- **Why a longer test period.** The test period carries the claims, so it gets more events.
- **Why the gap in December 2022.** The \[0, +5\] window of the last tuning event must finish before the test period begins.
- **Why stop in November 2026.** The full reaction to the last event is already in the price data.

**Missing news.** GDELT’s news graph has [no data from 14 June to 2 July 2025](https://arxiv.org/abs/2611.11316). Trading days from 16 June to 2 July 2025 are excluded. So are the five after them, when a returning feed could look like a spike. A partial reconstruction exists, but it holds about 14% of normal volume and cannot support a spike rule.

**The same rule for every gap.** GDELT normally publishes every 15 minutes. A trading day, counted from one market close to the next, is excluded when at least half of its 15-minute batches are missing. So are the five trading days after it. Excluded days cannot hold an event, cannot be drawn as random dates, and are left out of the 60-day medians. The one-half cutoff is a **Guess**, chosen from article counts alone, before any returns were calculated. In the tuning period it removes 33 trading days from 9 October to 24 November 2020 and 6 from 11 to 18 November 2022. None of the four known export actions below falls on those days.

## Event types and keyword rules

Rules read English headlines only, ignore capital letters, and match whole words. A `*` matches any ending. All word lists are a **Guess** until they are checked against labeled headlines.

### Chip filter

Four of the five types must first pass this filter.

- **Counts:** `semiconductor*`, `chip`, `chips`, `chipmaker*`, `chipmaking`, `microchip*`, `DRAM`, `NAND`, `lithography`, `TSMC`, `Taiwan Semiconductor`, `Nvidia`, `ASML`, `AMD`, `Intel`, `Micron`, `Applied Materials`, `Lam Research`, `SMIC`
- **Rejects:** `blue chip*`, `blue-chip*`, `bargaining chip*`, `chip in`, `chip away`, `chips away`, `eat chips`, `eating chips`, `chip shop*`, `frozen chip*`, `apple chips`, `corn chip*`, `kale chip*`, `potato chip*`, `chocolate chip*`, `fish and chips`, `poker`, `casino`, `macular` (the other AMD), `intel official*`, `intel report`, `intel agenc*`, `intel on`, `intel investigation*`, `intel leader*`, `US intel`, `House intel`, `Senate intel`, `Russia bounty`, and `microchip*` with `dog`, `cat` or `pet`

### The five types

| Type | Headline must contain | Left out or tagged |
| --- | --- | --- |
| Export restriction | Chip filter, plus `export control*`, `export curb*`, `export ban*`, `export restriction*`, `export licen*`, `entity list`, `blacklist*`, `sanction*`, `embargo*` or `chip ban`. Also `ban`, `bans`, `banned`, `curb*`, `restrict*` or `block*` together with `China`, `Chinese`, `Beijing`, `Huawei` or `Russia*`, unless the headline has `takeover*` | Tagged as easing: `ease*`, `lift*`, `relax*`, `resume*`, `suspend*`, `rescind*`, `waive*` |
| Military tension | `Taiwan` or `Taipei`, plus `military`, `drill*`, `warship*`, `warplane*`, `fighter jet*`, `missile*`, `invasion`, `invade*`, `blockade`, `incursion*`, `live-fire` or `air defense zone` | No chip filter, because these headlines rarely mention chips |
| Supply disruption | Chip filter, plus `shortage*`, `outage*`, `halt*`, `shutdown*`, `disrupt*`, `factory fire`, `plant fire`, `blaze`, `earthquake`, `typhoon`, `drought`, `power cut*`, `blackout*`, `contaminat*`, `lockdown*` or `walkout*` | Tagged as easing: `shortage*` with `ease*`, `easing`, `ends` or `over` |
| Subsidy or policy | Chip filter, plus `subsidy`, `subsidies`, `subsidis*`, `subsidiz*`, `CHIPS Act`, `chips bill`, `tax credit*`, `state aid`, `incentive*`, `industrial policy`, `federal funding` or `government funding` | `tariff*` goes to a separate list |
| Demand news | Chip filter, plus `demand`, `orders`, `outlook`, `forecast*`, `glut`, `oversupply`, `inventor*`, `slump*` or `downturn` | Any headline that matches a type above, or contains `market`, `industry analysis`, `industry report`, `competitive landscape` or `CAGR` (mostly adverts for market reports) |

A headline that matches several types takes the first match in the table’s order. **Guess.**

### From headlines to events

1. **Group by trading day.** Each group runs from one New York market close to the next. News after the close, or on a weekend, belongs to the next trading day. That day is day 0.
2. **Remove copies.** The same headline counts once per day. Record how many different news sites ran matching headlines.
3. **Adjust for volume.** Divide matching headlines by all English articles in that group.
4. **Find spikes.** A type has an event when its share is at least 3 times its median over the previous 60 trading days, and at least 10 sites covered it. **Guess**, both numbers.
5. **Avoid double counting.** After an event, the same type cannot fire again for 5 trading days. **Guess.**
6. **Choose one type.** If two types spike on one day, the larger spike relative to its own median wins.

If the median is zero, use the smallest nonzero share from those 60 days. If there is none, the 10-site rule decides alone.

**Details fixed while building.** Copies are headlines that start the same way once capitals and punctuation are ignored. The 60-day median uses the last 60 days that were not excluded. An event is tagged as easing when more than half of its headlines are. Closes are taken as 4 pm New York time, so the few early closes are ignored.

**First event list.** The tuning period first gave 132 events. Claude read the main headlines behind each one and judged 13 to be clear mistakes, such as a helicopter crash and an appeal to eat French fries. Word mix-ups that could happen again were fixed (`subside` read as a subsidy, `chip away`, food, spy “intel” and company takeovers). One-off mistakes were left alone. The list now has 129 events: 40 demand news, 38 military tension, 22 export restriction, 15 supply disruption and 14 subsidy or policy. About 5 clear mistakes remain. None is tagged as easing. No returns were used.

### Checking the rules

Claude, an AI model, labels 350 headlines from the tuning period: 50 matches per type, plus 100 that passed the chip filter but matched no type. Dates and prices stay hidden while labeling. Copies of a story are drawn only once, and the rules’ own answer stays hidden too. The target is at least 80% correct for each type. **Guess**, both numbers.

**Who labelled.** These are AI labels, not human ones. Claude also wrote the code for the rules and knows their word lists, so it is not a fully independent judge. It answered without opening the rules’ guesses, and saved its answers before any score was calculated. Linn then labels the last 5 headlines without seeing Claude’s answers. Five is too few to prove the labels are right, so this is only a hint, and the README reports how often the two agree. Result: they agreed on 0 of 3, with 2 not sure, so no person has confirmed Claude’s labels. An earlier attempt by Linn at 74 headlines was unreliable (it matched Claude on 11 of 67) and is kept in `labels/hand_labels.csv` but not used.

**First scores and one change.** Export restriction scored 42 of 49, military tension 47 of 49, supply disruption 47 of 50 and subsidy or policy 46 of 49. Demand news scored only 17 of 49, mostly because of adverts for market reports. So its rule now rejects `market` and no longer uses `boom*`, and the chip filter rejects `intel on`. On 50 new demand news headlines, also labelled by Claude, the changed rule scored 36 of 48, or 75%. That is still below the target. It is accepted for now because demand news is only a comparison. The cost is that real demand news containing the word `market` is missed.

The rules should also catch four known export actions from the tuning period: [May 2020](https://www.govinfo.gov/content/pkg/FR-2020-05-19/html/2020-10856.htm) and [August 2020](https://www.federalregister.gov/documents/2020/08/20/2020-18213/addition-of-huawei-non-us-affiliates-to-the-entity-list-the-removal-of-temporary-general-license-and) on Huawei, [December 2020](https://cov.com/-/media/files/corporate/publications/2020/12/commerce-department-adds-77-companies-and-individuals-to-the-entity-list-many-in-china-and-issues-huawei-faqsbilingual.pdf) on 77 firms and people, and [7 October 2022](https://referently.com/us-chip-export-controls-timeline-every-major-bis-rule-on-china-since-2022/) on AI chips and chipmaking tools. **All four are on the first event list.** The August 2020 one is a day late, on 18 August, because an event on 10 August blocked that type for five trading days.

## Measuring the reaction

Each event gets one number per window: the average abnormal return of the eight stocks (TSM, NVDA, ASML, AMD, INTC, MU, AMAT, LRCX), equally weighted.

**Expected return.** For each stock, fit a straight line of its daily return on SPY’s daily return. Use the 120 trading days from day -130 to day -11. **Guess** on the exact length. Skip earlier event days of any type, and require at least 80 days left. (The first draft also skipped the day before and after each event. That left too few days for 106 of the 129 events, a problem found by counting dates alone.)

**Abnormal return.** This is the actual return minus the return the line predicts. Adding it up over a window gives the cumulative abnormal return (CAR).

| Window | What it captures | Role |
| --- | --- | --- |
| \[-1, +1\] | The day before, the day of and the day after. Catches leaks and slow news. | Main result |
| \[0, +5\] | The event day and the next five trading days. Shows whether the move lasts or reverses. | Second result |

**Why average the eight stocks first.** Chip stocks move together, so eight stocks on one day are not eight independent results. Treating them as independent [finds effects that are not there too often](https://ideas.repec.org/a/oup/rfinst/v23y2010i11p3996-4025.html). The sample size is the number of events.

**Why SPY and not SOXX.** Measuring against a chip fund would subtract the sector-wide move the study is looking for. SOXX is reported as a ninth series instead. It [switched to a different index in June 2021](https://www.businesswire.com/news/home/20210422006109/en/BlackRock-Announces-Product-Updates-to-Two-iShares-ETFs), so its history mixes two baskets.

**Overlapping events.**

- For \[-1, +1\], if a different type fires within 2 trading days of an earlier event, keep the earlier one and log the later one.
- For \[0, +5\], use only events with no other event within 5 trading days on either side.

In the tuning period, \[-1, +1\] keeps 98 events: 29 military tension, 29 demand news, 15 export restriction, 13 supply disruption and 12 subsidy or policy. \[0, +5\] keeps only 27, and no geopolitical type reaches 10. The second result may therefore have too few events to test.

## Tests

The random-date placebo is the main judge of whether a result is real. A standard t-test across events is reported beside it.

### Random-date placebo

1. For each event type, draw as many random trading days as there are real events, with the same number in each calendar quarter. This keeps calm and volatile periods in balance.
2. Apply the same spacing rules and calculate the same average CAR.
3. Repeat 5,000 times with the random seed fixed at 20261225.
4. The p-value is the share of random draws at least as far from the placebo average as the real result, counting the real result as one draw.

Random dates for one type are at least 6 trading days apart, the same gap as real events. They are not checked against other types. Real event days stay in the pool. If event days are nothing special, they are as likely to be drawn as any other. Days without news data are excluded for both real and random dates.

As a check on the method, run the t-test on every random draw. About 5% should come out significant at the 5% level. A much higher share means the test is broken.

### Questions tested

| Question | Test | Role |
| --- | --- | --- |
| Does each of the four geopolitical types move chip stocks? | Average CAR against placebo, two-sided, with a Holm correction for testing several types | Main |
| Do the four types differ from each other? | Shuffle the type labels among events 5,000 times and compare the spread between averages (squared distance from the overall average, weighted by number of events) | Main |
| Are moves unusually large in either direction, including demand news? | Average size of CAR, ignoring sign, against placebo | Second |

Demand news appears only in the third question, because good and bad demand news would cancel out in an average.

A type needs at least 10 events in the test period to be tested. **Guess.** With fewer, show its events and make no claim. If three-day CARs vary by about 3.5%, 10 events can reliably detect only moves of about 3% or more, before the Holm correction. The 3.5% is a **Guess** to replace with the figure from random days in the tuning period.

### Prediction check (extra, proposed)

Can past reactions help predict the next one? This is an extra question, not a main result. It is not a trading strategy.

- **What is predicted.** The average abnormal return of the eight stocks over days +1 to +5. Day 0 is left out because an event is confirmed only at that day's close.
- **Prediction.** The average of the same figure for earlier events of the same type, using only events whose day +5 has already passed. At least 5 such events are needed. **Guess.**
- **Simple guesses to beat.** Zero, and the average of all earlier events of any type.
- **Score.** The average size of the miss across test-period events, with all three methods scored on the same events. If the prediction does not beat both simple guesses, the README says so.

### Checks fixed in advance

All six are reported for \[-1, +1\], whatever they show. A check that cannot run is reported as such.

- Leave out each stock in turn.
- Leave out February to April 2020, the COVID crash.
- Set each stock’s average outperformance (alpha) to zero. A long rally before an event can make the expected return too high.
- Replace SPY with RSP, the equal-weight S&P 500 fund, because Nvidia is itself a large part of SPY.
- Leave out a stock when its own earnings fall inside the window.
- Draw random dates only from days more than 1 trading day from any real event. (The first draft said 5, but only 60 of 707 days qualified. This was found with real event dates and invented prices.)

## Rules against look-ahead

Returns never choose a rule, even in the tuning period. Word lists and spike thresholds are judged only on headline labels and event counts.

1. Pull tuning-period headlines. Adjust the rules using labels alone.
2. Commit the word lists, thresholds, windows and tests to the repository, with a date. This is the lock. `scripts/lock_rules.py` records the time and a fingerprint of each rule file, and the code refuses to calculate real results without it.
3. Calculate tuning-period returns to find bugs and measure normal variation. A bug fix is allowed and logged. A rule change is not.
4. Pull test-period headlines and prices. Run once and report everything.
5. Any later change is labeled exploratory in the README and does not replace the main result.

**What is already known.** The test period is not truly unseen. Its big chip headlines are public, and a list of export actions through 2026 was read while this design was written. Two protections follow:

- Words that became prominent mainly after 2022 are left out of the filter, such as `gallium`, `HBM` and `GPU`. Some real events will be missed as a result.
- News from December 2026 onward is reserved as a fresh sample. The locked rules can be run on it later without changes.

## Data to pull

Pull tuning-period data first. Test-period data waits until the rules are locked.

| Data | Tuning pull | Test pull | Source |
| --- | --- | --- | --- |
| Headlines, links, sites and timestamps that pass the chip filter or mention Taiwan or Taipei | 23 Sep 2019 to 31 Dec 2022 | 1 Jan 2023 to 30 Nov 2026 | GDELT Global Knowledge Graph on BigQuery |
| Count of all English articles per 15 minutes | Same | Same | Same |
| Daily adjusted closing prices for the 8 stocks, SPY, SOXX and RSP | 2 Jan 2019 to 31 Dec 2022 | 3 Jan 2023 to 8 Dec 2026 | Yahoo Finance through `yfinance` |
| Earnings dates for the 8 stocks | 2020 to 2022 | 2023 to 2026 | SEC EDGAR |

The headline pull is wider than the rules on purpose. Word lists can then change before the lock without pulling again.

**Cost.** BigQuery’s free tier covers [1 TiB of queries a month](https://cloud.google.com/bigquery/pricing), and its sandbox [needs no credit card](https://docs.cloud.google.com/bigquery/docs/sandbox?hl=el). GDELT’s own example [read 15 GB for 15 days](https://blog.gdeltproject.org/announcing-partitioned-gdelt-bigquery-tables/). A free dry run on 25 December 2026 measured the tuning pull at about 200 GiB: 21 for 2019, 66 for 2020, 60 for 2021 and 53 for 2022. It fits in one monthly allowance.

Use the `gkg_partitioned` table with a date filter, since the ordinary table is read in full every time. Save results to local files, because sandbox tables expire after 60 days.

The GDELT search API is not enough by itself. It returns [at most 250 articles per search](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/), and its article lists reach back [only three months](https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/).

FRED series are not needed for this version.

## Limits

- **This measures reactions, not a trading strategy.** The \[-1, +1\] window starts before the news, and spikes are confirmed only at the close.
- **The stock list was chosen with hindsight.** All eight are large survivors, so results describe these firms and not the whole industry.
- **News volume is not importance.** A small event on a quiet day can spike, and a gradual change may never do so.
- **GDELT timestamps show when an article was processed.** The true publication time may be earlier, which can push late-day news to the next trading day.
- **English headlines only.** Early reports in Chinese, Korean, Japanese or Dutch are missed.
- **Sample size is unknown.** The number of events per type stays open until the tuning headlines are pulled.

## Sources

- [GDELT: page titles added to the news graph, September 2019](https://blog.gdeltproject.org/gkg-2-0-now-includes-page-titles/)
- [ReGKG-2025: the missing GDELT period of June and July 2025](https://arxiv.org/abs/2611.11316)
- [GDELT: partitioned BigQuery tables](https://blog.gdeltproject.org/announcing-partitioned-gdelt-bigquery-tables/)
- [GDELT: search API launch](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) and [search range update](https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/)
- [Google: BigQuery pricing](https://cloud.google.com/bigquery/pricing) and [sandbox limits](https://docs.cloud.google.com/bigquery/docs/sandbox?hl=el)
- [BlackRock: SOXX index change, 2021](https://www.businesswire.com/news/home/20210422006109/en/BlackRock-Announces-Product-Updates-to-Two-iShares-ETFs)
- [Kolari and Pynnönen, 2010: event studies with correlated returns](https://ideas.repec.org/a/oup/rfinst/v23y2010i11p3996-4025.html) (abstract only)
- [Referently: timeline of US chip export controls](https://referently.com/us-chip-export-controls-timeline-every-major-bis-rule-on-china-since-2022/), a secondary source

The links to the 2020 export actions were found by search and not read in full.
