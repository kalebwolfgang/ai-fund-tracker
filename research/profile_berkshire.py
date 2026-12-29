"""Berkshire's profile, February 2018 to November 2026 (older reports are mostly missing from the open copy; August 2022 is too). python profile_berkshire.py [show]   -> data/labels/report_cards/BRK.csv
Its release has no word about the quarter, ever, so there is no tone and the word clues can't exist. What it does say: operating earnings, and how much of its own stock it bought. FIXED BEFORE LOOKING:
  shrinks     operating earnings below a year ago        -> no guess
  slower      their growth 5+ points below its last 4    -> no guess
  bought a lot   $5 billion or more of its own stock in the quarter   -> guess: BETTER next year (it says it only buys when the stock is cheap)
  stopped     no buying in the quarter (since November 2024)          -> guess: WORSE next year
Reports come out on Saturdays, so the first close that knew is Monday's, whatever day the SEC form was filed."""
from cards import *
import report_map

BOUGHT = table("2020-08 5.1|2020-11 9|2021-08 6|2021-11 7.6|2022-03 6.9|2022-11 1.05|2023-03 2.6|2023-08 1.4|2023-11 1.1|2024-02 2.2|2024-08 0.345|2024-11 0|2025-02 0|2025-05 0|2025-08 0|2025-11 0|2026-03 0|2026-05 0|2026-08 0|2026-11 0")      # as the release says; the half-year totals show 2.6 for early 2024, all of 2024 = 2.9; silent since May 2025


def cards():
    rows = []
    for f, x in texts("BRK", 3000).items():
        o = re.search(r"Operating earnings[ $|]*([\d,]+)[ $|]*([\d,]+)", x); d = re.search(r"(?:January|February|March|April|May|June|July|August|September|October|November|December) \d+, \d{4}", x)
        if f < "2018" or not o or not d: continue
        day = str(pd.to_datetime(d[0]))[:10]; report_map.EARLY[("BRK", day)] = 0; rows.append(dict(filed=day, form=f, tone=np.nan, growth=100 * (num(o[1]) / num(o[2]) - 1), operating=num(o[1]), bought=BOUGHT.get(f[:7], np.nan), hard=0, headline=False))
    x = finish("BRK", pd.DataFrame(rows)); x["shrinks"] = x.growth < 0; x["bought a lot"] = (x.bought >= 5).where(x.filed >= "2020-05"); x["stopped"] = (x.bought == 0).where(x.filed >= "2020-05"); return x


if __name__ == "__main__":
    x = cards(); save("BRK", x)
    if "show" in sys.argv: show(x, ["shrinks", "bought a lot", "stopped"]); print(x[["filed", "growth", "bought", "jump_vs_spy", "1y_vs_spy"]].round(0).to_string())
    else: print(len(x)); print(x[["filed", "form", "growth", "operating", "bought", "first_close"]].to_string())
