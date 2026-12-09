# Corrections to the thesis index

The scored layer used in the thesis' map algebra (`v_scs_algebra`, one score per tract and variable; the thesis rasters `V01.tif` to `V25.tif` hold the same values) was checked against the raw values in the same layer, the indicator base of the thesis and the IBGE 2010 census tables. Five scores did not match the variable described in Quadro 4.5 (p. 215) or the scoring rule (p. 216):

| Variable | Problem in the published scores | Correction | Tracts rescored |
|---|---|---|---|
| v24, % of dwellings with water supply (IBGE 2010) | The raw value (0 to 56%, median 0) is not a water variable: it matches no 2010 census water variable and follows the share of the street network opened after 2010 (r = 0.98 with the share of street length opened in 2010–2023 in the thesis' indicator base). Inverted, it gave the top score (100) to 110 of the 144 tracts | Share of permanent private dwellings on the general water network (Domicilio01, V012 / V002), inverted | 139 |
| v02, % of commercial establishments (City 2022) | The score was computed from population density, not from the share of commercial units: it orders the tracts exactly by density, inverted, and is unrelated to the commercial share | Natural breaks on the share of commercial units (`v02_comerc`), inverted | 74 |
| v07, % of households above 10 minimum wages per capita (IBGE 2010) | Scored from the number of households, not their share | Share of private households (DomicilioRenda, V013 over V005–V014, the denominator of v08) | 32 |
| v03, % of educational establishments (City 2022) | The middle class (one educational unit) scored 50, off the 20–100 scale of the layers | 60 | 3 |
| v05, % of white people (IBGE 2010) | White residents are divided by residents in permanent private dwellings, so four tracts pass 100%. Three were capped at 100; the fourth (100.3%) fell outside the classes and scored 20 | 100, the top class | 1 |

Effect: the index falls by 3.2 points on average (largest fall 7.4), almost all from v24; v24 alone moves 39 tracts to another class, v02 alone 7, v05 one. With the thesis thresholds, 41 of the 144 tracts move to a lower class (30 medium to low, 11 high to medium); none moves up. With the thesis' class shares instead (the 70 lowest, the next 54 and the top 20), 18 tracts change class.

| Thesis class → corrected | Low | Medium | High |
|---|---|---|---|
| Low (70) | 70 | 0 | 0 |
| Medium (54) | 30 | 24 | 0 |
| High (20) | 0 | 11 | 9 |

![Two maps of the census tracts in low, medium and high fragmentation: the index as published in the thesis and the corrected index, with the tracts that changed class outlined](img/map_before_after.png)

Tables in `outputs_dir/tables`: `corrections.csv`, `index_before_after.csv`, `class_changes.csv`.

## Known limitations

Kept from the thesis and not refined: fixed thresholds of 50 and 55 (pp. 217–218); total street length, not density (v23); educational units counted from the City cadastre, which marks them in only 6 tracts (v03); 2019 subnormal agglomerates (v11, p. 132); the layer's natural breaks for the other 18 variables; 2010 census tracts.
