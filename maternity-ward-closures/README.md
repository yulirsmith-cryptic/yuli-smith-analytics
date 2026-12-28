# Where California stopped delivering babies

At least 61 California hospitals have closed their maternity wards since 2012, and 41 of them (67%) did it in 2020 or later. This repo maps every one I could document. Two more have been announced: one set for April 2027 and one with no date yet.

Open the [interactive map](https://yulirsmith-cryptic.github.io/yuli-smith-analytics/maternity-ward-closures/index.html). You can move through the years, zoom to a region, and look up any hospital in the table below it.

![Map of closures](figures/closures_map.png)

## What I found

- **Closures came in two big waves.** Twelve hospitals closed their units in 2020 and another twelve in 2023. No other year had more than eight.
- **Los Angeles County lost 20 units, a third of the total.** San Diego County lost 5, Orange County 4, and Riverside and Ventura counties 3 each.
- **Most of these hospitals stopped offering birth care without shutting down.** In 7 cases the whole hospital closed; in the other 54 only the maternity ward did at the time.

![Closures by year](figures/closures_by_year.png)

Several of these are near Temecula, where I practice: Fallbrook, Oceanside, Poway, Hemet and Corona.

## Data

| File | What it is |
|---|---|
| `data/calmatters_closures_2025-08-25.csv` | 59 closures from 2012 to August 2025, [compiled by CalMatters](https://github.com/CalMatters/maternity-closures-data) and shared under the Apache 2.0 license |
| `data/added_closures.csv` | Two closures from January 2026 and two announced ones that I added, each with its source |
| `data/notes.csv` | Updates on hospitals whose status changed, with sources |
| `data/city_points.csv` | City locations from GeoNames (CC BY 4.0) |
| `data/ca_counties.geojson` | County outlines from the U.S. Census Bureau, by way of [us-atlas](https://github.com/topojson/us-atlas) |

CalMatters counts a unit as closed if it shut for good, moved more than five miles away within a health system, or was suspended with no date to reopen.

## Run it

```
pip install -r requirements.txt
python src/build_map.py
```

This rebuilds the map, the charts and the tables in `output/`.

## Limits

- California doesn't publish an official list of these closures, so this one may be missing some. It's thinnest from September 2025 on, where I relied on a news search.
- For the two 2026 closures, my sources are the announcements made in advance. I didn't find a later report confirming the date.
- Closing years are approximate, and dots sit at the center of each city instead of the hospital's address.
- The map counts closures. It doesn't show which hospitals still deliver babies or how far families have to drive.
- Birth centers and home birth midwives aren't here yet. They were part of my earlier mapping work on this topic, and I'd like to add them.

The code and the first draft of this page were written with help from Claude, an AI assistant.

Yuli Smith, LM, CPM, IBCLC
