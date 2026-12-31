# K7 as an equation

The best strategy so far (Dec 29, 2026). Only tested on the past, pretend money only, not investment advice. The same rules in words: [`WHERE_WE_ARE.md`](WHERE_WE_ARE.md). Code: `research/k7_today.py`.

## The whole thing

```
K7 = (1 - 0.05 x J) x [ 1/4 Climb + 1/4 Research + 1/4 Recipe* + 1/4 Votes* ]  +  0.05 x (each of the J jumps)

J = number of forecast jumps held, 0 to 6
```

`rank(x)` = the stock's place from 0 (worst) to 1 (best) in its list that day.
Lead = how far the stock is ahead of SPY.

## The four parts

```
Climb    = 30 best of the 1,000 biggest by   rank[ rank(lead of the last year without the last month)
                                                 + rank(lead of 6 months)
                                                 + rank(distance above the 200-day average) ]  +  1/4 News

Research = 30 best of the 1,000 biggest by   rank( research spending / company value )         +  1/4 News

           Climb and Research only if  rank(place in managers' funds) > 0.20

Recipe   = 10 best of the 100 biggest tech by   ( Trend + News + Funds + Report ) / 4

           Trend  = rank( distance above the 200-day average )
           News   = rank( how often big outlets name it )
           Funds  = rank[ rank(money managers have in it) + rank(managers buying - managers selling) ]
           Report = rank[ rank(last beat - its usual beat) + rank(growth - growth before) + rank(forecast growth - growth now) ]

Votes    = 10 best of the 100 biggest tech by   (how many of our 10 lists hold it)  +  1/2 rank(Recipe)
```

## The four safety rules

```
1  Brake        Heat = average 6-month lead of the part's own ten best
                Part* = Part                       if Heat <= 25 points
                Part* = 1/2 Part + 1/2 Safe        if Heat >  25 points          Safe = 1/2 Banks + 1/2 Industry

2  Too far      no new buy if   (stock now / stock 3 years ago) / (SPY now / SPY 3 years ago)  >=  4.5
                (Climb, Recipe, Votes)

3  Let it grow  stake tomorrow = stake today x (1 + the stock's return),   never over 25% of its ten
                (Recipe, Votes; Climb and Research are set back to equal money every month)

4  Keep         Climb, Research: sold when out of the best 90       Recipe, Votes: sold when out of the best 25
```

## A forecast jump

```
buy 5% for 126 trading days if   forecast growth >= 15%
                           and   forecast growth - last growth >= 10 points
                           and   operating profit / assets is in the better half of the 1,000
                           and   the company is one of the 100 biggest in tech, assets grew 60% or less in a year
                           and   Heat of the Recipe <= 25

bought 5 trading days after the first close with the report. While the Recipe is hot it waits, and is bought 5 days after it cooled off.
It is over when the company reports again (or after 126 days) before it was bought. Six at most; a seventh is let go.
```

## When

**K8** = K7 + 5% extra on each stock that is on Climb's 30 and also on Research's 30 or Votes' 10, only the half of them furthest ahead of SPY over 6 months, eight at most, none that is "too far". The money comes evenly from everything else (`collector/k8.py`).

Decided every 21 trading days, bought one day later, the four parts evened out every 63 days, 0.15% on whatever is traded.

## The score

```
Score = (average quarterly lead over SPY x 4) / (how much it jumps around x 2) x square root of the years
K7 2012 to Nov 2026:  +14.2 points a year,  score 5.2,  worst 12 months 10 behind
K8                 :  +18.4 points a year,  score 5.8,  worst 12 months 10 behind
```

Found after many tries on these same years, and 2023 to 2026 were unusually good (+26.4 a year, before that +10.2). A smaller version made +4.3 on 2001 to 2012. On new days expect about +5.
