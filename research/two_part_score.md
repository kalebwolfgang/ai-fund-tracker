# The two-part score: what the stock should do + what its area should do
Kaleb's idea, December 29, 2026. **Written down before any test.** To be run when enough tech companies are read (`tech_cards.py`), not before.

**Score of a stock on a day = area part + stock part**, in points against SPY over the next 12 months.

1. **Area part (is all of tech doing it?).** Of all the tech companies read so far that reported in the last 100 days: the share whose words are weaker than their own last 4 reports, and the share whose sales growth is 5+ points slower. Each is compared with its own past 5 years. The area part = what the tech ETF (XLK) did against SPY after similar past months.
2. **Stock part (is it this company alone?).** What this company did against the tech ETF after its own earlier reports of the same kind (weaker words or not, slower growth or not). A company with few cases leans on the average of all tech companies: weight = its cases / (its cases + 8).
3. **Only the past counts.** On every day the score may use only reports, and yearly results, that were already finished by then.

**What it has to beat:** SPY; the tech ETF; the same score with the two parts mixed up between companies (200 times); and the area part alone, to see what the stock part adds. Before mid 2019 and after, both. Companies bought or gone stay in.

## Smaller buckets inside tech (Kaleb, December 29, 2026)
**Not to be tested before enough of tech is read.** "Tech" is too wide: a chip maker and a payroll company don't move together. Two steps:
1. **Every tech company in a bucket**, fixed by what it sells and not by how it did, for example: chips; machines that make chips; computers and storage; network gear; business software; security software; consumer internet and ads; games; payments; IT services; parts and connectors. The area part of the score then becomes the bucket, not all of tech.
2. **The businesses inside one company.** Google's search ads and its cloud are two different businesses, and so are Amazon's shop and AWS, or Microsoft's Windows, Office and Azure. Most releases give the sales of each part, so each part can be put in its own bucket: Google Cloud next to AWS and Azure, Google's ads next to Meta's. A company's score is then its parts, weighted by their size.


## The first bucket test: the plan (written December 29, 2026, before any test)
**When:** once about 100 tech companies are read (76 after batch 7). Kaleb said yes to planning it.

**The idea.** Companies in one bucket don't report on the same day. If Micron says orders are falling, that may tell us about Western Digital, which reports three weeks later. One company's report can't call its own stock, but the first ones in a bucket might call the rest.

**The buckets** are in `data/labels/tech_buckets.csv`: 13 of them, one per company, by what it mostly sells. New companies get theirs when they are read, before their returns are shown. A bucket needs at least 4 companies that were around at the time; smaller ones (games, payments, security, parts) sit out until they have them.

**The signals (2),** from the companies in the bucket that reported in the 45 days before:
1. how far they beat their own forecast, compared with their own usual beat;
2. how much their sales growth sped up or slowed down.

**What they should call (4),** always for a company that has not reported yet:
1. whether it beats its own forecast by more or less than usual;
2. whether its sales growth speeds up or slows down;
3. its stock against the tech ETF, from the close after the others reported to the close after its own report;
4. the whole bucket against the tech ETF over the next 3 months.

That is **2 x 4 = 8 versions and no more.** All 8 are reported, good or bad.

**What counts as real:**
- right more often than the same signal taken from companies OUTSIDE the bucket (else it is just "all of tech", not the bucket);
- better than 95 of 100 when the companies are dealt into random buckets of the same size, 200 times;
- the same direction before and after mid 2015;
- with 8 tries, one lucky "1 in 20" is expected, so a single pass is a lead, not a find. It must then hold on the next 50 companies, untouched.

**The result (December 29, 2026, 96 companies, `bucket_test.py`, table in the README):** the three business versions passed (growth speeds up together; a faster bucket means a bigger beat), about 58% to 59% right. One business version and all four stock versions failed: coin flips. The own bucket adds only about one point to what all of tech already says. So the area part can help to call a company's RESULTS, not its stock.

**The parts inside one company** (Google's ads and its cloud) come after this: it needs the sales of each part, which most releases give but which have to be read out by hand.
