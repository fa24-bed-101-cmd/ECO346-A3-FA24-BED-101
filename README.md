# ECO346 Assignment 3 | Raahim Ali Imran | FA24-BED-101 | Section A
Code: `code/assignment3.py` (Python). Run from this folder. Focus country: k = 101, Kenya (KEN).

## Q1
- Countries with a 2023 value: **210**
- Map units with a value: ISO_A3 **167**, ISO_A3_EH **169** (best), ADM0_A3 **167**
- Units with no value (excl. Antarctica), 7: French Southern and Antarctic Lands, Kosovo, Lesotho, Northern Cyprus, Somaliland, Ukraine, Western Sahara
- Data rows with no map unit: **41**

ISO_A3 misses France and Norway because this map file does not give them their usual three-letter codes under that key; ISO_A3_EH does. Most unmatched rows are small islands, territories or city-states, which a 1:110m world map is too coarse to draw.

- Kenya: **4.5%** in 2023; it has a map unit.

![Q1](figures/q1_solar_2023_equalearth.svg)

## Q2
| Continent | Web Mercator % | Equal Earth % |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

![Q2](figures/q2_mercator_vs_equalearth.svg)

A choropleth should use Equal Earth. Readers judge how widespread a value is by the area it colors. Web Mercator gives Europe 31.1% of land area and Africa only 10.2%, making Europe look three times larger. Equal Earth, which preserves area, gives Africa 22.2% and Europe 17.1%.

## Q3
- Countries on the map with a change: **169** (148 rises, 20 zero, 1 fall)
- Falls: **1** (Slovakia, -0.004 points)
- Largest increase: **Palestine, 40.0 points**
- Kenya: **+4.16 points**

![Q3](figures/q3_change_2013_2023.svg)

I chose a sequential palette: of 169 countries, 148 rose, 20 did not change and only one fell, by almost nothing. A diverging palette would spend half its colors on declines that barely exist, leaving fewer shades to separate the increases and suggesting a two-sided pattern.

## Bonus
![Dorling](figures/bonus_dorling.svg)

Sizing by population shows where people live. China, India and other populous countries become dominant, while large, thinly populated areas such as Australia shrink. High shares in small-population countries, such as Namibia, look far less important than on the map. Countries without data are omitted.
