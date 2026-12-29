# Changes after the lock

The rules were locked on 27 December 2026. Bug fixes are allowed and listed here. Rule changes are not allowed.

**Locked rule files changed so far: none.**

## 28 December 2026: code added before any 2023 to 2026 result was calculated

The final test was run once, after everything here except the saved file for the two December events.

None of this changes a locked file. Where the rules did not spell out a detail, the choice is written here first.

- **Earnings check.** Earnings dates come from Yahoo Finance instead of SEC EDGAR, which the design named. A stock is left out of an event if the day it reported, or the first day prices could react, is inside [-1, +1]. A report after 4 pm New York time can only move prices on the next trading day. Random days are treated the same way. If all eight stocks are left out, the event is dropped from this check only.
- **Prices.** The final test uses one new download covering 2019 to 8 December 2026. Adjusted prices shift slightly after each dividend, so joining two downloads could create a false jump. Daily returns for 2019 to 2022 match the earlier download to within 0.0002 percentage points.
- **Events before the test period.** Events from 2020 to 2022 are not measured again. They are used only to keep their days out of "normal" days and to notice overlaps in early January 2023.
- **Too little history.** The rules require at least 80 normal days before an event. In the final test, events and random days without them are left out, and the number of events left out is printed.
- **COVID check.** It does not apply, because February to April 2020 is before the test period. It is reported that way.
- **Two events between the lists.** The 2020 to 2022 list ends on 15 December 2022 and the test list starts on 3 January 2023. Two events fall between them, on 22 and 27 December 2022. The final test did not measure them, but kept those days out of "normal" days, as the rules require. They were saved in `outputs/events_late_december_2022.csv` after the run so the averages can be recalculated from public files.
- **One run only.** The final test refuses to run a second time.
