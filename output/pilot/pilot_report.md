# Pilotaz: wariant bazowy na okresie projektowym

Okres: 2016-01 - 2021-12 (holdout 2022-01 - 2025-12 nieuzywany).
Strategia: ranking 12-1, gorny tercyl (8 z 23 spolek), rowne wagi, rebalancing miesieczny, long-only, USD.
Koszt jednej strony transakcji wg scenariusza; spolki o nizszej plynnosci (LPE.PA, AMB.WA, CSW-A.TO) x2 (D13).

## Wyniki

| portfel                    |   miesiace |   CAGR_% |   zmiennosc_roczna_% |   Sharpe |   maks_obsuniecie_% |   najgorszy_miesiac_% |   skosnosc |   kurtoza_nadwyzkowa |   sredni_obrot_mies_% |
|:---------------------------|-----------:|---------:|---------------------:|---------:|--------------------:|----------------------:|-----------:|---------------------:|----------------------:|
| Momentum 12-1, koszt 0 pb  |         72 |   23.653 |               18.577 |    1.19  |             -21.587 |                -9.739 |      0.47  |                0.622 |                39.676 |
| Momentum 12-1, koszt 10 pb |         72 |   22.969 |               18.583 |    1.16  |             -21.811 |                -9.791 |      0.472 |                0.619 |                39.676 |
| Momentum 12-1, koszt 25 pb |         72 |   21.949 |               18.594 |    1.114 |             -22.146 |                -9.87  |      0.473 |                0.616 |                39.676 |
| Momentum 12-1, koszt 50 pb |         72 |   20.265 |               18.615 |    1.037 |             -22.702 |               -10.001 |      0.476 |                0.609 |                39.676 |
| MSCI World (URTH)          |         72 |   13.944 |               14.274 |    0.924 |             -21.108 |               -13.092 |     -0.559 |                2.266 |                 0     |

Miesiace, w ktorych strategia (25 pb) pobila MSCI World: 38 z 72.

Wykres: `pilot_equity.png`; miesieczne wyniki: `pilot_monthly.csv`; sklad portfela: `pilot_holdings.csv`.

## Diagnostyka: skad pochodzi wynik (nie benchmark)

Najwiekszy wklad spolek (suma miesiecznych wkladow do stopy zwrotu portfela):

|           |   miesiace_w_portfelu_% |   suma_wkladow_mies_% |
|:----------|------------------------:|----------------------:|
| RADICO.NS |                      58 |                  25.9 |
| 600519.SS |                      86 |                  21.8 |
| 000858.SZ |                      76 |                  20.5 |
| SAM       |                      50 |                  16.9 |
| AMB.WA    |                      57 |                  16.9 |
| CPR.MI    |                      65 |                  12.2 |
| RCO.PA    |                      46 |                  11.5 |
| TWE.AX    |                      49 |                   6.6 |

| portfel                                                   |   CAGR_% |   Sharpe |
|:----------------------------------------------------------|---------:|---------:|
| Rowne wagi, wszystkie 23 spolki (tylko diagnostyka)       |   16.626 |    0.986 |
| Momentum 12-1, 25 pb, bez RADICO.NS, 600519.SS, 000858.SZ |   10.79  |    0.622 |

Portfel rownowazony wszystkich spolek pokazuje, jaka czesc przewagi nad MSCI World to wynik sektora,
a nie wyboru spolek. Wariant bez trzech spolek o najwiekszym wkladzie pokazuje wrazliwosc na pojedyncze spolki.

Pilotaz nie jest testem hipotez: sluzy sprawdzeniu danych i kodu. Testy istotnosci (Ledoit i Wolf, 2008;
alfa, DSR) sa czescia etapu wynikow.
