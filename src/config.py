"""Wspolne ustawienia projektu. Wszystkie zalozenia badania sa w jednym miejscu."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "config"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "output"

UNIVERSE_FILE = CONFIG_DIR / "universe.csv"

# Okres danych. Od 2012 r., bo momentum resztowe potrzebuje 36 miesiecy historii
# (Blitz i in., 2011), a sygnal 12-1 kolejnych 12 miesiecy.
START_DATE = "2012-01-01"
END_DATE = "2026-01-01"          # wylacznie: ostatni dzien danych to 2025-12-31

# Podzial danych (decyzja w rejestrze). Holdoutu NIE uzywamy przed etapem wynikow.
DESIGN_START = "2016-01"
DESIGN_END = "2021-12"
HOLDOUT_START = "2022-01"
HOLDOUT_END = "2025-12"

# Benchmark: MSCI World przez ETF (total return dzieki Adj Close).
BENCHMARK = "URTH"               # iShares MSCI World ETF, USD, notowany od 2012
BENCHMARK_CHECK = "IWDA.L"       # iShares Core MSCI World UCITS (USD) - kontrola krzyzowa

# Kursy walut z Yahoo. Wartosc "usd_per" mowi, czy kurs to USD za 1 jednostke waluty.
#   "GBPUSD=X" -> ile USD za 1 GBP  (usd_per = True)
#   "CNY=X"    -> ile CNY za 1 USD  (usd_per = False, trzeba odwrocic)
FX_TICKERS = {
    "GBP": ("GBPUSD=X", True),
    "EUR": ("EURUSD=X", True),
    "AUD": ("AUDUSD=X", True),
    "CNY": ("CNY=X", False),
    "INR": ("INR=X", False),
    "CAD": ("CAD=X", False),
    "DKK": ("DKK=X", False),
    "BRL": ("BRL=X", False),
    "HKD": ("HKD=X", False),
    "CLP": ("CLP=X", False),
    "PLN": ("PLN=X", False),
}

# Czynniki Famy-Frencha dla rynkow rozwinietych (USD), biblioteka K. Frencha.
FRENCH_BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = {
    "developed_3_factors": "Developed_3_Factors_CSV.zip",
    "developed_momentum": "Developed_Mom_Factor_CSV.zip",
}
