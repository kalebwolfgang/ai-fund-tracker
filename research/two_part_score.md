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
