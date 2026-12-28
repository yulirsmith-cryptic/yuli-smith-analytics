# Data

All birth counts come from CDC WONDER, Natality 2016-2025 expanded, pulled on December 28, 2026. State: California. Counts were copied from the results tables into these files and checked against CDC's own state totals.

| File | Grouped by | Years |
|---|---|---|
| `state_payer_by_year.csv` | Year, source of payment for delivery | 2016 to 2025 |
| `county_payer_2016_2025.csv` | County of residence, year, source of payment for delivery | 2016 and 2025 |
| `other_payer_detail_2021.csv` | County of residence, source of payment for delivery (expanded) | 2021, Monterey and San Diego only |
| `ca_counties.geojson` | County outlines from [us-atlas](https://github.com/topojson/us-atlas), based on U.S. Census Bureau maps | |

"Suppressed" means CDC hid the count because it is between 1 and 9. "Withheld" marks one more cell I left out so that no hidden count can be worked out from the totals. A payer with no row for a county had no births that year.

"Medicaid" is CDC's label. In California that is Medi-Cal.

## Citation

Centers for Disease Control and Prevention, National Center for Health Statistics. National Vital Statistics System, Natality on CDC WONDER Online Database. Data are from the Natality Records 2016-2025, as compiled from data provided by the 57 vital statistics jurisdictions through the Vital Statistics Cooperative Program. Accessed at http://wonder.cdc.gov/natality-expanded-current.html on Dec 28, 2026.

## If you reuse this

CDC's [data use restrictions](https://wonder.cdc.gov/datause.html) apply. Use the counts for statistical reporting and analysis only, don't publish counts of nine or fewer births, and don't try to identify anyone.
