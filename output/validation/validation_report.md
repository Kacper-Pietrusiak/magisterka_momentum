# Raport walidacji danych

Dane surowe: `data/raw/2026-11-25/`. Raport wygenerowany skryptem `src/02_validate.py`.

## Spolki

| ticker        | spolka                | waluta   | pierwsza_data   | ostatnia_data   |   sesje |   braki_adj_close |   maks_przerwa_dni |   dni_bez_zmiany_ceny_% |   dni_zerowy_wolumen_% |   skrajne_stopy_zwrotu |   skoki_adj_close |   miesiace_malo_sesji |   zmiennosc_roczna_% |
|:--------------|:----------------------|:---------|:----------------|:----------------|--------:|------------------:|-------------------:|------------------------:|-----------------------:|-----------------------:|------------------:|----------------------:|---------------------:|
| DGE.L         | Diageo                | GBP      | 2012-01-03      | 2025-12-31      |    3535 |                 0 |                  5 |                     0.9 |                    0   |                      0 |                 0 |                     0 |                 20.6 |
| RI.PA         | Pernod Ricard         | EUR      | 2012-01-02      | 2025-12-31      |    3581 |                 0 |                  6 |                     1.5 |                    0.1 |                      0 |                 0 |                     0 |                 21   |
| BF-B          | Brown-Forman          | USD      | 2012-01-03      | 2025-12-31      |    3520 |                 0 |                  5 |                     0.8 |                    0   |                      0 |                 0 |                     0 |                 24.4 |
| RCO.PA        | Remy Cointreau        | EUR      | 2012-01-02      | 2025-12-31      |    3581 |                 0 |                  6 |                     1.6 |                    0.1 |                      0 |                 0 |                     0 |                 28.5 |
| CPR.MI        | Campari               | EUR      | 2012-01-02      | 2025-12-30      |    3552 |                 0 |                  6 |                     2.5 |                    0.1 |                      0 |                 0 |                     0 |                 26.2 |
| 600519.SS     | Kweichow Moutai       | CNY      | 2012-01-04      | 2025-12-31      |    3398 |                 0 |                 11 |                     0.5 |                    0.1 |                      0 |                 0 |                     0 |                 30.2 |
| 000858.SZ     | Wuliangye Yibin       | CNY      | 2012-01-04      | 2025-12-31      |    3398 |                 0 |                 11 |                     2.6 |                    1.9 |                      0 |                 0 |                     0 |                 35.2 |
| UNITDSPR.NS   | United Spirits        | INR      | 2012-01-02      | 2025-12-31      |    3453 |                 0 |                  6 |                     0.2 |                    0.2 |                      1 |                 0 |                     0 |                 35.9 |
| RADICO.NS     | Radico Khaitan        | INR      | 2012-01-02      | 2025-12-31      |    3453 |                 0 |                  6 |                     0.5 |                    0.1 |                      0 |                 0 |                     0 |                 39.6 |
| CSW-A.TO      | Corby Spirit and Wine | CAD      | 2012-01-03      | 2025-12-31      |    3512 |                 0 |                  5 |                     4.8 |                    0.1 |                      0 |                 0 |                     0 |                 18.3 |
| ABI.BR        | AB InBev              | EUR      | 2012-01-02      | 2025-12-31      |    3579 |                 0 |                  5 |                     1.1 |                    0   |                      0 |                 0 |                     0 |                 25.8 |
| HEIA.AS       | Heineken              | EUR      | 2012-01-02      | 2025-12-31      |    3581 |                 0 |                  5 |                     0.8 |                    0   |                      0 |                 0 |                     0 |                 21   |
| CARL-B.CO     | Carlsberg             | DKK      | 2012-01-02      | 2025-12-30      |    3494 |                 0 |                  6 |                     2.7 |                    0   |                      0 |                 0 |                     0 |                 22.5 |
| TAP           | Molson Coors          | USD      | 2012-01-03      | 2025-12-31      |    3520 |                 0 |                  5 |                     0.5 |                    0   |                      0 |                 0 |                     0 |                 26.8 |
| ABEV3.SA      | Ambev                 | BRL      | 2012-01-02      | 2025-12-30      |    3478 |                 0 |                  6 |                     2.9 |                    0.4 |                      0 |                 5 |                     0 |                 25.6 |
| 0168.HK       | Tsingtao Brewery      | HKD      | 2012-01-03      | 2025-12-31      |    3447 |                 0 |                  6 |                     3.2 |                    0.5 |                      0 |                 0 |                     0 |                 34.4 |
| UBL.NS        | United Breweries      | INR      | 2012-01-02      | 2025-12-31      |    3453 |                 0 |                  6 |                     0.6 |                    0.4 |                      0 |                 0 |                     0 |                 33.1 |
| STZ           | Constellation Brands  | USD      | 2012-01-03      | 2025-12-31      |    3520 |                 0 |                  5 |                     0.3 |                    0   |                      1 |                 0 |                     0 |                 28.7 |
| SAM           | Boston Beer           | USD      | 2012-01-03      | 2025-12-31      |    3520 |                 0 |                  5 |                     0.2 |                    0   |                      2 |                 0 |                     0 |                 37.9 |
| TWE.AX        | Treasury Wine Estates | AUD      | 2012-01-03      | 2025-12-31      |    3544 |                 0 |                  5 |                     4.8 |                    0.3 |                      1 |                 0 |                     0 |                 31.9 |
| CONCHATORO.SN | Concha y Toro         | CLP      | 2012-01-02      | 2025-12-30      |    3481 |                 0 |                  6 |                     2.3 |                    0.1 |                      0 |                 0 |                     0 |                 23.6 |
| LPE.PA        | Laurent-Perrier       | EUR      | 2012-01-02      | 2025-12-31      |    3581 |                 0 |                  6 |                    16.2 |                    0.1 |                      0 |                 0 |                     0 |                 20.2 |
| AMB.WA        | Ambra                 | PLN      | 2012-01-02      | 2025-12-30      |    3581 |                 0 |                  6 |                    14.4 |                    3   |                      0 |                 8 |                     0 |                 28.8 |

## Kursy walut (USD za 1 jednostke waluty lokalnej)

| waluta   | ticker_yahoo   | pierwsza_data   | ostatnia_data   |   braki |   USD_za_1_jednostke_poczatek |   USD_za_1_jednostke_koniec |   skrajne_zmiany |
|:---------|:---------------|:----------------|:----------------|--------:|------------------------------:|----------------------------:|-----------------:|
| AUD      | AUDUSD=X       | 2012-01-02      | 2025-12-31      |       0 |                      1.0208   |                    0.6698   |                0 |
| BRL      | BRL=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.53697  |                    0.182608 |                0 |
| CAD      | CAD=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.979528 |                    0.730209 |                0 |
| CLP      | CLP=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.001926 |                    0.001111 |                5 |
| CNY      | CNY=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.159109 |                    0.142937 |                0 |
| DKK      | DKK=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.17421  |                    0.157285 |                0 |
| EUR      | EURUSD=X       | 2012-01-02      | 2025-12-31      |       0 |                      1.29601  |                    1.17473  |                0 |
| GBP      | GBPUSD=X       | 2012-01-02      | 2025-12-31      |       0 |                      1.5512   |                    1.34672  |                0 |
| HKD      | HKD=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.128768 |                    0.128524 |                0 |
| INR      | INR=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.018865 |                    0.01114  |                0 |
| PLN      | PLN=X          | 2012-01-02      | 2025-12-31      |       0 |                      0.290427 |                    0.278412 |                0 |

## Benchmark: URTH vs IWDA.L (miesieczne stopy zwrotu)

|                           |   wartosc |
|:--------------------------|----------:|
| miesiace_wspolne          |  167      |
| korelacja_miesieczna      |    0.9712 |
| srednia_roznica_mies_%    |    0.015  |
| odchylenie_roznicy_mies_% |    0.963  |
| URTH_CAGR_%               |   11.77   |
| IWDA_CAGR_%               |   11.67   |

## Czynniki Famy-Frencha (rynki rozwiniete)

|                    | wartosc                   |
|:-------------------|:--------------------------|
| pierwszy_miesiac   | 1990-07-31                |
| ostatni_miesiac    | 2026-09-30                |
| kolumny            | Mkt-RF, SMB, HML, RF, WML |
| miesiace_2012_2025 | 168                       |
| braki_2012_2025    | 0                         |

## Flagi do sprawdzenia (29)

| ticker      | check                 | date       |    value | note                                                 |
|:------------|:----------------------|:-----------|---------:|:-----------------------------------------------------|
| 600519.SS   | przerwa w notowaniach | 2020-02-03 |  11      | dni kalendarzowych bez notowan                       |
| 600519.SS   | przerwa w notowaniach | 2023-10-09 |  11      | dni kalendarzowych bez notowan                       |
| 600519.SS   | przerwa w notowaniach | 2024-02-19 |  11      | dni kalendarzowych bez notowan                       |
| 000858.SZ   | przerwa w notowaniach | 2020-02-03 |  11      | dni kalendarzowych bez notowan                       |
| 000858.SZ   | przerwa w notowaniach | 2023-10-09 |  11      | dni kalendarzowych bez notowan                       |
| 000858.SZ   | przerwa w notowaniach | 2024-02-19 |  11      | dni kalendarzowych bez notowan                       |
| UNITDSPR.NS | skrajna stopa zwrotu  | 2012-11-12 |   0.3473 | sprawdz: split, blad danych albo prawdziwe zdarzenie |
| ABEV3.SA    | skok Adj/Close        | 2015-01-08 |   0.0615 | podejrzana korekta o dywidende lub split             |
| ABEV3.SA    | skok Adj/Close        | 2022-12-20 |   0.0527 | podejrzana korekta o dywidende lub split             |
| ABEV3.SA    | skok Adj/Close        | 2023-12-20 |   0.0523 | podejrzana korekta o dywidende lub split             |
| ABEV3.SA    | skok Adj/Close        | 2024-12-20 |   0.0551 | podejrzana korekta o dywidende lub split             |
| ABEV3.SA    | skok Adj/Close        | 2025-12-19 |   0.0554 | podejrzana korekta o dywidende lub split             |
| STZ         | skrajna stopa zwrotu  | 2013-02-14 |   0.3723 | sprawdz: split, blad danych albo prawdziwe zdarzenie |
| SAM         | skrajna stopa zwrotu  | 2020-07-24 |   0.2565 | sprawdz: split, blad danych albo prawdziwe zdarzenie |
| SAM         | skrajna stopa zwrotu  | 2021-07-23 |  -0.2602 | sprawdz: split, blad danych albo prawdziwe zdarzenie |
| TWE.AX      | skrajna stopa zwrotu  | 2020-01-29 |  -0.2596 | sprawdz: split, blad danych albo prawdziwe zdarzenie |
| AMB.WA      | skok Adj/Close        | 2012-10-10 |   0.0613 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2014-10-16 |   0.0526 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2015-10-20 |   0.0613 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2016-10-19 |   0.0686 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2017-10-20 |   0.0558 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2018-10-23 |   0.0612 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2022-11-02 |   0.0521 | podejrzana korekta o dywidende lub split             |
| AMB.WA      | skok Adj/Close        | 2025-10-31 |   0.059  | podejrzana korekta o dywidende lub split             |
| FX CLP      | skrajna zmiana kursu  | 2014-04-10 |  98.9634 | sprawdz, czy to nie blad notowania                   |
| FX CLP      | skrajna zmiana kursu  | 2014-04-11 |  -0.99   | sprawdz, czy to nie blad notowania                   |
| FX CLP      | skrajna zmiana kursu  | 2016-12-22 | 131.754  | sprawdz, czy to nie blad notowania                   |
| FX CLP      | skrajna zmiana kursu  | 2016-12-23 |  -0.9925 | sprawdz, czy to nie blad notowania                   |
| FX CLP      | skrajna zmiana kursu  | 2022-07-21 |   0.133  | sprawdz, czy to nie blad notowania                   |
