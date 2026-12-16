# AI Fund Tracker

A daily record of what AI and theme-focused ETFs are actually buying and selling.

Many fund companies post their full holdings on their websites every day. This project collects those files each day, keeps a dated copy, and shows what changed. The goal is to see when professional money is moving **into** or **out of** an area, and to spot it early.

> This is a research and data project. Nothing here is investment advice.

## The core idea

One fund changing its mind means little. Funds have different ideas all the time.

The signal is **overlap**: when about **5 different fund companies** add a theme (or meaningfully raise its weight) around the same time, something real is probably happening.

That is why the list is wide (158 funds) and spread across 21 companies, instead of following one or two funds closely.

## The fund list

The full approved list is in [`funds.csv`](funds.csv): 158 funds from 21 companies.

Selection rules:

- **Real, established financial companies only.** Long-history firms, not grifters. The funds themselves can be new.
- **Prefer manager-picked (active) funds** over rules-based index funds, but keep some of both.
- **Include each company's specific theme funds**, not just its AI fund.
- **At least 15 to 20 different companies**, so the "5 companies" rule has room to work.
- **Skipped:** rare earth and metals funds, ARK, Harbor, Columbia Threadneedle, Themes ETFs, Range, Defiance, Corgi, Tema, Xtrackers, Pacer.

### Buckets

Each company is sorted by the kind of signal it gives:

| Bucket | What it tells us | Companies |
|---|---|---|
| **Scouts** | Niche specialists. Usually first to a new theme. | Roundhill, WisdomTree, Global X, KraneShares, Amplify |
| **Pickers** | Managers using judgment. Shows conviction. | Alger, Franklin Templeton, Janus Henderson, TCW, T. Rowe Price, Baron, Goldman Sachs, JPMorgan, Neuberger Berman, Matthews |
| **Hybrids** | Mix of picked and rules-based funds. | BlackRock, Fidelity |
| **Confirmers** | Big rules-based or mainstream funds. Shows when a theme has gone mainstream and where investor money is flowing. | First Trust, Invesco, State Street, VanEck |

The sweet spot to watch for: **2 or 3 Scouts plus at least 1 Picker** moving into a theme before most of the Confirmers do.

## How it will work

**Rule: no AI in the daily process.** Everything runs on plain Python scripts. The scripts download public files, save them, and compare them with simple math. AI was only used once, to find where each company posts its data.

1. **Collect (every weekday).** A GitHub Action downloads each company's daily holdings file and saves a dated copy in this repo.
2. **Compare.** Each day is compared to the day before:
   - new stocks added
   - stocks dropped
   - big weight changes
   - shares outstanding and total fund size (money flowing in or out of the fund)
3. **Spot overlap.** Flag when several companies move into or out of the same stock or theme.
4. **Show it.** A simple web page with daily trackers:
   - stock prices
   - new adds and no longer held
   - compare any two dates
   - theme alerts when the "5 companies" rule triggers

Older history can be filled in later from the quarterly holdings reports funds file with the SEC (Form N-PORT).

## Status

| Step | Status |
|---|---|
| Build the fund list | Done (158 funds, 21 companies) |
| Test each company's daily data source | Done: all 21 companies (see [`DATA_SOURCES.md`](DATA_SOURCES.md)) |
| One data standard for every fund | Done (see [`DATA_STANDARD.md`](DATA_STANDARD.md)) |
| Daily collector + GitHub Action | In progress: 8 of 21 companies live (Roundhill, KraneShares, Amplify, Alger, Franklin Templeton, Janus Henderson, TCW, T. Rowe Price); paused: WisdomTree, Global X (bot checks) |
| Daily change reports | Not started |
| Web interface | Not started |
