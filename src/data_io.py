"""Wczytywanie danych surowych. Wspolne dla walidacji, budowy danych i backtestu."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pandas as pd

import config as C


def latest_raw_dir() -> Path:
    """Najnowszy folder z danymi surowymi (data/raw/<data pobrania>)."""
    dirs = sorted(p for p in C.RAW_DIR.iterdir() if p.is_dir())
    if not dirs:
        raise FileNotFoundError("Brak danych w data/raw - uruchom najpierw src/01_download.py")
    return dirs[-1]


def load_universe(included_only: bool = True) -> pd.DataFrame:
    u = pd.read_csv(C.UNIVERSE_FILE, dtype=str)
    return u[u["included"] == "1"].reset_index(drop=True) if included_only else u


def load_yahoo_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"], index_col="Date")
    return df.sort_index()


def load_prices(raw: Path, ticker: str) -> pd.DataFrame:
    return load_yahoo_csv(raw / "prices" / f"{ticker}.csv")


def load_benchmark(raw: Path, ticker: str) -> pd.DataFrame:
    return load_yahoo_csv(raw / "benchmark" / f"{ticker}.csv")


def load_fx_usd_per_local(raw: Path, currency: str) -> pd.Series:
    """Kurs jako liczba USD za 1 jednostke waluty lokalnej (Close z Yahoo)."""
    if currency == "USD":
        raise ValueError("USD nie wymaga przeliczenia")
    _, usd_per = C.FX_TICKERS[currency]
    s = load_yahoo_csv(raw / "fx" / f"{currency}.csv")["Close"]
    s = s.where(s > 0)
    return (s if usd_per else 1.0 / s).rename(currency)


def load_french(raw: Path, key: str) -> pd.DataFrame:
    """Miesieczna czesc pliku K. Frencha jako ulamki (0.01 = 1%), indeks = koniec miesiaca."""
    fname = C.FRENCH_FILES[key]
    with zipfile.ZipFile(raw / "factors" / fname) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(","))
    rows = []
    for l in lines[start + 1:]:
        first = l.split(",")[0].strip()
        if len(first) == 6 and first.isdigit():
            rows.append(l)
        elif rows:
            break  # koniec czesci miesiecznej (dalej sa dane roczne)
    df = pd.read_csv(io.StringIO(lines[start] + "\n" + "\n".join(rows)), skipinitialspace=True)
    df = df.rename(columns={df.columns[0]: "month"})
    df.columns = [c.strip() for c in df.columns]
    df["month"] = pd.to_datetime(df["month"].astype(str).str.strip(), format="%Y%m") + pd.offsets.MonthEnd(0)
    df = df.set_index("month").apply(pd.to_numeric, errors="coerce")
    df = df.mask(df <= -99.99)
    return df / 100.0
