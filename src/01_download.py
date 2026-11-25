"""Krok 1: pobranie danych surowych.

Pobiera:
  - dzienne notowania spolek z universe.csv (included = 1),
  - dzienne kursy walut potrzebne do przeliczenia na USD,
  - benchmark MSCI World (URTH) i ETF kontrolny (IWDA.L),
  - czynniki Famy-Frencha i momentum dla rynkow rozwinietych (pliki ZIP).

Kazde uruchomienie zapisuje dane w NOWYM folderze data/raw/<data pobrania>/,
wiec dane surowe nigdy nie sa nadpisywane (wymog promotora). W folderze
powstaje tez download_log.csv i meta.json, czyli dowod pozyskania danych.

Uruchomienie (z glownego folderu projektu):
    python src/01_download.py
"""
from __future__ import annotations

import json
import platform
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

PRICE_COLS = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]


def fetch_yahoo(ticker: str, retries: int = 3) -> pd.DataFrame:
    """Dzienne notowania z Yahoo, bez korekty cen (Close i Adj Close osobno)."""
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            df = yf.download(
                ticker,
                start=C.START_DATE,
                end=C.END_DATE,
                auto_adjust=False,
                actions=False,
                progress=False,
                threads=False,
                multi_level_index=False,
            )
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if df.empty:
                raise ValueError("pusta odpowiedz")
            missing = [c for c in PRICE_COLS if c not in df.columns]
            if missing:
                raise ValueError(f"brak kolumn {missing}")
            df = df[PRICE_COLS].copy()
            df.index = pd.to_datetime(df.index).tz_localize(None)
            df.index.name = "Date"
            return df
        except Exception as err:  # noqa: BLE001
            last_err = err
            time.sleep(3 * attempt)
    raise RuntimeError(f"{ticker}: nie udalo sie pobrac ({last_err})")


def fetch_url(url: str, dest: Path) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return len(data)


def main() -> None:
    stamp = datetime.now().strftime("%Y-%m-%d")
    out = C.RAW_DIR / stamp
    if out.exists() and any(out.iterdir()):
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
        out = C.RAW_DIR / stamp
    for sub in ("prices", "fx", "benchmark", "factors"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    universe = pd.read_csv(C.UNIVERSE_FILE, dtype=str)
    universe = universe[universe["included"] == "1"]
    log = []

    def record(kind, ticker, path, df=None, status="ok", error=""):
        log.append({
            "kind": kind,
            "ticker": ticker,
            "file": str(path.relative_to(out)) if path else "",
            "rows": len(df) if df is not None else "",
            "first_date": df.index.min().date() if df is not None and len(df) else "",
            "last_date": df.index.max().date() if df is not None and len(df) else "",
            "status": status,
            "error": error,
        })

    jobs = [("price", t, out / "prices" / f"{t}.csv") for t in universe["ticker"]]
    needed_ccy = sorted(set(universe["currency"]) - {"USD"})
    jobs += [("fx", C.FX_TICKERS[c][0], out / "fx" / f"{c}.csv") for c in needed_ccy]
    jobs += [("benchmark", t, out / "benchmark" / f"{t}.csv") for t in (C.BENCHMARK, C.BENCHMARK_CHECK)]

    for i, (kind, ticker, path) in enumerate(jobs, 1):
        print(f"[{i}/{len(jobs)}] {kind:9s} {ticker} ...", end=" ", flush=True)
        try:
            df = fetch_yahoo(ticker)
            df.to_csv(path)
            record(kind, ticker, path, df)
            print(f"ok ({len(df)} wierszy, {df.index.min().date()} - {df.index.max().date()})")
        except Exception as err:  # noqa: BLE001
            record(kind, ticker, None, status="blad", error=str(err))
            print(f"BLAD: {err}")
        time.sleep(1)  # nie obciazamy serwera

    for name, fname in C.FRENCH_FILES.items():
        path = out / "factors" / fname
        print(f"factors   {fname} ...", end=" ", flush=True)
        try:
            size = fetch_url(C.FRENCH_BASE + fname, path)
            log.append({"kind": "factors", "ticker": name, "file": str(path.relative_to(out)),
                        "rows": "", "first_date": "", "last_date": "", "status": "ok",
                        "error": f"{size} B"})
            print("ok")
        except Exception as err:  # noqa: BLE001
            log.append({"kind": "factors", "ticker": name, "file": "", "rows": "",
                        "first_date": "", "last_date": "", "status": "blad", "error": str(err)})
            print(f"BLAD: {err}")

    pd.DataFrame(log).to_csv(out / "download_log.csv", index=False)
    meta = {
        "downloaded_at": datetime.now().isoformat(timespec="seconds"),
        "source_prices": "Yahoo Finance przez biblioteke yfinance",
        "source_factors": C.FRENCH_BASE,
        "yfinance_version": yf.__version__,
        "pandas_version": pd.__version__,
        "python": platform.python_version(),
        "start_date": C.START_DATE,
        "end_date_exclusive": C.END_DATE,
        "tickers": list(universe["ticker"]),
        "fx": {c: C.FX_TICKERS[c][0] for c in needed_ccy},
        "benchmark": [C.BENCHMARK, C.BENCHMARK_CHECK],
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))

    errors = [r for r in log if r["status"] != "ok"]
    print(f"\nZapisano w: {out}")
    print(f"Pobrane: {len(log) - len(errors)} / {len(log)}")
    if errors:
        print("Bledy (uruchom skrypt ponownie albo sprawdz ticker):")
        for r in errors:
            print(f"  - {r['ticker']}: {r['error']}")


if __name__ == "__main__":
    main()
