# How many California births does Medi-Cal pay for?

People in maternal health say "about 40%" all the time. I wanted to check it against birth certificates and see what the number looks like closer to home.

It holds up. Medi-Cal paid for 40.6% of California births in 2025. But that average covers a wide spread; it's 21% in Placer and Alameda counties and 67% in Merced.

![Map of Medi-Cal's share of births by county](figures/county_map_2025.png)

## What I found

- **The state share has been close to 40% since 2019.** It was 43.4% in 2016, fell to 39.5% in 2021, and has stayed between 40.5% and 40.7% since.
- **In 11 of the 35 counties CDC names, Medi-Cal pays for half or more of births.** Merced, Tulare, Kern, Fresno, Imperial and Madera are all above 60%.
- **The Inland Empire runs above the state.** San Bernardino is at 48.3% and Riverside is at 47.2%. San Diego, right next door, is at 31.6%.

![Medi-Cal and private insurance shares by year](figures/state_trend.png)

When Medi-Cal changes what it pays for midwives, doulas or birth centers, the effect won't land evenly. A county where two out of three births are on Medi-Cal feels it very differently from one where it's one in five.

## Treat these with care

Seven counties moved by 10 points or more between 2016 and 2025: Merced, Madera, Humboldt, Stanislaus, San Joaquin, Monterey and El Dorado. Some of that may be real, and some of it may be a change in how hospitals fill in the payer box. This data can't tell me which.

Monterey is the clearest example. Its Medi-Cal share drops from 52.7% to 28.1%, but another 34% of its 2025 births are listed under "Other." In 2021, the last year CDC splits that group for California, most of Monterey's "Other" births were labeled as another government program. I wouldn't quote Monterey's number without calling someone there first.

![Medi-Cal share by county, 2016 and 2025](figures/county_change.png)

## How it works

1. I pulled the counts from [CDC WONDER](https://wonder.cdc.gov/natality-expanded-current.html), which is built from birth certificates. They are grouped by the mother's county of residence, the year, and the main payer for the delivery.
2. `src/births.py` turns the counts into shares of births with a known payer. If the unknowns are counted too, the 2025 state share is 40.4%.
3. `analysis.ipynb` makes the tables in `output/` and the charts in `figures/`.

To run it:

```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```

As a check, KFF reports 40.3% for 2024, and this data gives 40.3% for that year when every birth is counted.

## Limits

- CDC only names counties with 100,000 people or more. The other 23, mostly rural, share one number (49.2%).
- CDC hides counts of 1 to 9, and those cells are left out here. The most a hidden cell could move any county's Medi-Cal share is about a quarter of a point.
- The payer is whatever was recorded on the birth certificate, which can differ from who paid in the end.
- 2016 and 2025 are the only years I pulled by county, so the county chart shows two points and not a trend.

The data, the exact queries and CDC's terms are described in [data/README.md](data/README.md). The code and the first draft of this page were written with Claude.

Yuli Smith, LM, CPM, IBCLC
