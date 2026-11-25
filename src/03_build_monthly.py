"""Krok 3: dane przetworzone - stopy zwrotu w USD.

Z najnowszego folderu data/raw/<data>/ buduje w data/processed/:
  fx_usd_per_local_daily.csv   kursy (USD za 1 jednostke) po korekcie bledow (D10)
  fx_corrections.csv           lista poprawionych notowan kursow
  prices_usd_daily.csv         Adj Close spolek przeliczony na USD (kurs z tego samego dnia)
  returns_usd_daily.csv        dzienne stopy zwrotu w USD (do szacowania zmiennosci)
  returns_usd_monthly.csv      miesieczne stopy zwrotu w USD (ceny z ostatniej sesji miesiaca)
  benchmark_monthly.csv        miesieczne stopy zwrotu URTH i IWDA.L (USD)
  factors_monthly.csv          Mkt-RF, SMB, HML, WML, RF (ulamki)
  coverage_monthly.csv         liczba sesji spolki w kazdym miesiacu
Dane surowe nie sa zmieniane.

Uruchomienie:
    python src/03_build_monthly.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import data_io as D  # noqa: E402

SPIKE = 0.5   # jednodniowy skok kursu > 50%, ktory nastepnego dnia sie odwraca = blad notowania


def clean_fx(s: pd.Series) -> tuple[pd.Series, list[dict]]:
    """Usuwa jednodniowe skoki kursu odwracajace sie nastepnego dnia (D10)."""
    s = s.copy()
    fixes = []
    r = s.pct_change()
    r_next = r.shift(-1)
    bad = (r.abs() > SPIKE) & ((1 + r) * (1 + r_next) - 1).abs().lt(0.1)
    for d in s.index[bad]:
        fixes.append({"waluta": s.name, "data": d.date(), "kurs_bledny": s.loc[d]})
    s[bad] = pd.NA
    s = s.ffill()
    for f in fixes:
        f["kurs_po_korekcie"] = s.loc[pd.Timestamp(f["data"])]
    return s, fixes


def main() -> None:
    raw = D.latest_raw_dir()
    out = C.PROCESSED_DIR
    out.mkdir(parents=True, exist_ok=True)
    uni = D.load_universe()

    # Kursy walut
    fx, fixes = {}, []
    for ccy in sorted(set(uni["currency"]) - {"USD"}):
        s, f = clean_fx(D.load_fx_usd_per_local(raw, ccy))
        fx[ccy] = s
        fixes += f
    fx = pd.DataFrame(fx).sort_index()

    # Ceny w USD: Adj Close * kurs z tego samego dnia (ostatni znany kurs, jesli brak notowania FX)
    prices_usd, sessions = {}, {}
    for _, row in uni.iterrows():
        p = D.load_prices(raw, row["ticker"])["Adj Close"].dropna()
        if row["currency"] != "USD":
            rate = fx[row["currency"]].reindex(fx.index.union(p.index)).ffill().reindex(p.index)
            p = p * rate
        prices_usd[row["ticker"]] = p
        sessions[row["ticker"]] = p.groupby(p.index.to_period("M")).count()
    prices_usd = pd.DataFrame(prices_usd).sort_index()

    returns_daily = prices_usd.pct_change(fill_method=None)
    month_end = prices_usd.resample("ME").last()      # ostatnia sesja w miesiacu dla kazdej spolki
    returns_monthly = month_end.pct_change(fill_method=None).iloc[1:]

    bench = pd.DataFrame({
        t: D.load_benchmark(raw, t)["Adj Close"].resample("ME").last().pct_change(fill_method=None)
        for t in (C.BENCHMARK, C.BENCHMARK_CHECK)
    }).iloc[1:]

    factors = D.load_french(raw, "developed_3_factors").join(D.load_french(raw, "developed_momentum"))
    factors = factors.loc[returns_monthly.index.min():returns_monthly.index.max()]

    coverage = pd.DataFrame(sessions).fillna(0).astype(int)
    coverage.index = coverage.index.to_timestamp("M")

    fx.to_csv(out / "fx_usd_per_local_daily.csv", index_label="Date")
    pd.DataFrame(fixes, columns=["waluta", "data", "kurs_bledny", "kurs_po_korekcie"]).to_csv(
        out / "fx_corrections.csv", index=False)
    prices_usd.to_csv(out / "prices_usd_daily.csv", index_label="Date")
    returns_daily.to_csv(out / "returns_usd_daily.csv", index_label="Date")
    returns_monthly.to_csv(out / "returns_usd_monthly.csv", index_label="month")
    bench.to_csv(out / "benchmark_monthly.csv", index_label="month")
    factors.to_csv(out / "factors_monthly.csv", index_label="month")
    coverage.to_csv(out / "coverage_monthly.csv", index_label="month")

    print(f"Dane surowe: data/raw/{raw.name}/  ->  data/processed/")
    print(f"Korekty kursow: {len(fixes)}")
    for f in fixes:
        print(f"  {f['waluta']} {f['data']}: {f['kurs_bledny']:.6f} -> {f['kurs_po_korekcie']:.6f}")
    print(f"Miesieczne stopy zwrotu: {returns_monthly.shape[0]} mies. x {returns_monthly.shape[1]} spolek, "
          f"{returns_monthly.index.min():%Y-%m} - {returns_monthly.index.max():%Y-%m}")
    print(f"Braki w miesiecznych stopach zwrotu: {int(returns_monthly.isna().sum().sum())}")


if __name__ == "__main__":
    main()
