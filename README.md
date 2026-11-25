# Momentum w sektorze alkoholowym – kod badania

Kod do pracy magisterskiej: czy strategia momentum na spółkach sektora alkoholowego
osiąga po kosztach i poza próbą projektową wyższy zwrot skorygowany o ryzyko niż MSCI World.

## Struktura

```
config/universe.csv     lista spółek (included = 1 w próbie, 0 wyłączone z uzasadnieniem)
src/config.py           wszystkie założenia: okres, podział danych, benchmark, waluty
src/01_download.py      krok 1: pobranie danych surowych
src/02_validate.py      krok 2: walidacja danych, raport w output/validation/
src/03_build_monthly.py krok 3: stopy zwrotu w USD (dzienne i miesięczne) w data/processed/
src/strategy.py         silnik backtestu: sygnał, wagi, obrót, koszty, miary
src/04_pilot.py         krok 4: pilotaż wariantu bazowego na okresie projektowym
src/05_segments.py      krok 5: stopy zwrotu wg grup produktowych (piwo, wino, alkohole mocne)
src/data_io.py          wczytywanie danych surowych (wspólne dla kolejnych kroków)
docs/rejestr_decyzji.md rejestr decyzji badawczych
data/raw/<data>/        dane surowe – każde pobranie w osobnym folderze, nigdy nie nadpisywane
data/processed/         dane przetworzone (kolejne kroki)
output/                 tabele, wykresy, raporty
```

Dane, założenia, obliczenia i wyniki są rozdzielone: założenia tylko w `src/config.py`
i `config/universe.csv`, dane surowe tylko w `data/raw/`, wyniki tylko w `output/`.

## Instrukcja uruchomienia

1. Zainstaluj Pythona 3.10 lub nowszego.
2. W głównym folderze projektu zainstaluj biblioteki:
   ```
   pip install -r requirements.txt
   ```
3. Pobierz dane:
   ```
   python src/01_download.py
   ```
   Skrypt wypisuje postęp i na końcu listę błędów. Jeśli któryś ticker się nie pobrał
   (Yahoo czasem przerywa połączenie), uruchom skrypt ponownie – powstanie nowy folder.
4. Sprawdź dane:
   ```
   python src/02_validate.py
   ```
   Raport: `output/validation/validation_report.md`, flagi do sprawdzenia: `output/validation/validation_flags.csv`.
5. Zbuduj dane przetworzone:
   ```
   python src/03_build_monthly.py
   ```
   Wynik: `data/processed/` (stopy zwrotu w USD, benchmark, czynniki, lista korekt kursów).
6. Pilotaż (tylko okres projektowy 2016–2021):
   ```
   python src/04_pilot.py
   ```
   Wynik: `output/pilot/` (tabela miar, wykres, skład portfela, diagnostyka).
7. Grupy produktowe (tylko okres projektowy):
   ```
   python src/05_segments.py
   ```
   Wynik: `output/segments/` (miary i stopy roczne grup, udział grup w portfelu momentum, wykresy).

## Co powstaje po pobraniu

W `data/raw/<data pobrania>/`:

| Plik | Zawartość |
|---|---|
| `prices/<ticker>.csv` | dzienne notowania spółki: Open, High, Low, Close, Adj Close, Volume, w walucie lokalnej |
| `fx/<waluta>.csv` | dzienne kursy walut z Yahoo (konwencja kursu w `src/config.py`) |
| `benchmark/URTH.csv`, `benchmark/IWDA.L.csv` | ETF-y na MSCI World w USD |
| `factors/*.zip` | czynniki Famy-Frencha i momentum dla rynków rozwiniętych (biblioteka K. Frencha), oryginalne pliki |
| `download_log.csv` | dla każdego pliku: liczba wierszy, pierwsza i ostatnia data, status |
| `meta.json` | data i godzina pobrania, źródła, wersje bibliotek, parametry |

## Źródła danych

- Notowania i kursy walut: Yahoo Finance (biblioteka `yfinance`), użytek niekomercyjny, badawczy.
- Czynniki ryzyka: Kenneth R. French Data Library, Dartmouth College.
