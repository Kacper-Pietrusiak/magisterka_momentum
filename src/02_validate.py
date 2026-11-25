"""Krok 2: walidacja danych surowych.

Sprawdza kazdy plik z najnowszego folderu data/raw/<data>/ i zapisuje raport
w output/validation/. Niczego nie poprawia: wynik walidacji sluzy do decyzji,
ktore trafiaja do rejestru decyzji (np. wylaczenie spolki, korekta danych).

Kontrole dla spolek:
  - zakres dat, liczba sesji, najdluzsza przerwa w notowaniach,
  - braki i ceny niedodatnie,
  - udzial dni z zerowa zmiana ceny i z zerowym wolumenem (miara plynnosci,
    Lesmond, Schill i Zhou, 2004),
  - skrajne dzienne stopy zwrotu (|r| > 25%),
  - skoki relacji Adj Close / Close (podejrzane korekty o dywidendy),
  - miesiace z mala liczba sesji.
Kontrole dla walut, benchmarku i czynnikow: pokrycie okresu, skrajne zmiany,
zgodnosc URTH z IWDA.L (czy oba wiernie odwzorowuja MSCI World).

Uruchomienie:
    python src/02_validate.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import data_io as D  # noqa: E402

EXTREME_DAILY = 0.25        # |dzienna stopa zwrotu| uznana za podejrzana
ADJ_RATIO_JUMP = 0.05       # skok relacji Adj Close / Close o > 5% w jeden dzien
LOW_SESSIONS = 10           # miesiac z mniej niz 10 sesjami
GAP_DAYS = 10               # przerwa w notowaniach dluzsza niz 10 dni kalendarzowych
ZERO_RET_WARN = 0.20        # > 20% dni bez zmiany ceny = niska plynnosc
FX_EXTREME = 0.10           # dzienna zmiana kursu > 10%


def check_prices(raw: Path, row: pd.Series, flags: list) -> dict:
    t = row["ticker"]
    df = D.load_prices(raw, t)
    close, adj, vol = df["Close"], df["Adj Close"], df["Volume"]

    def flag(kind, date, value, note):
        flags.append({"ticker": t, "check": kind, "date": date, "value": value, "note": note})

    n_nan = int(adj.isna().sum())
    n_nonpos = int((adj <= 0).sum())
    if n_nan:
        flag("braki", "", n_nan, "wiersze bez Adj Close")
    if n_nonpos:
        flag("cena<=0", "", n_nonpos, "ceny niedodatnie")

    ret = adj.pct_change().dropna()
    for d, r in ret[ret.abs() > EXTREME_DAILY].items():
        flag("skrajna stopa zwrotu", d.date(), round(r, 4), "sprawdz: split, blad danych albo prawdziwe zdarzenie")

    ratio = (adj / close).replace([np.inf, -np.inf], np.nan).dropna()
    rj = ratio.pct_change().dropna()
    for d, r in rj[rj.abs() > ADJ_RATIO_JUMP].items():
        flag("skok Adj/Close", d.date(), round(r, 4), "podejrzana korekta o dywidende lub split")

    gaps = df.index.to_series().diff().dt.days.dropna()
    for d, g in gaps[gaps > GAP_DAYS].items():
        flag("przerwa w notowaniach", d.date(), int(g), "dni kalendarzowych bez notowan")

    sessions = adj.groupby(adj.index.to_period("M")).count()
    low = sessions[sessions < LOW_SESSIONS]
    for p, n in low.items():
        flag("malo sesji w miesiacu", str(p), int(n), "miesiac z mala liczba notowan")

    zero_ret = float((close.diff().dropna() == 0).mean())
    zero_vol = float((vol == 0).mean())
    if zero_ret > ZERO_RET_WARN:
        flag("niska plynnosc", "", round(zero_ret, 3), "udzial dni bez zmiany ceny")

    return {
        "ticker": t,
        "spolka": row["name"],
        "waluta": row["currency"],
        "pierwsza_data": df.index.min().date(),
        "ostatnia_data": df.index.max().date(),
        "sesje": len(df),
        "braki_adj_close": n_nan,
        "maks_przerwa_dni": int(gaps.max()) if len(gaps) else 0,
        "dni_bez_zmiany_ceny_%": round(100 * zero_ret, 1),
        "dni_zerowy_wolumen_%": round(100 * zero_vol, 1),
        "skrajne_stopy_zwrotu": int((ret.abs() > EXTREME_DAILY).sum()),
        "skoki_adj_close": int((rj.abs() > ADJ_RATIO_JUMP).sum()),
        "miesiace_malo_sesji": len(low),
        "zmiennosc_roczna_%": round(100 * ret.std() * np.sqrt(252), 1),
    }


def check_fx(raw: Path, ccy: str, flags: list) -> dict:
    s = D.load_fx_usd_per_local(raw, ccy)
    r = s.pct_change().dropna()
    for d, v in r[r.abs() > FX_EXTREME].items():
        flags.append({"ticker": f"FX {ccy}", "check": "skrajna zmiana kursu", "date": d.date(),
                      "value": round(v, 4), "note": "sprawdz, czy to nie blad notowania"})
    return {
        "waluta": ccy,
        "ticker_yahoo": C.FX_TICKERS[ccy][0],
        "pierwsza_data": s.index.min().date(),
        "ostatnia_data": s.index.max().date(),
        "braki": int(s.isna().sum()),
        "USD_za_1_jednostke_poczatek": round(float(s.dropna().iloc[0]), 6),
        "USD_za_1_jednostke_koniec": round(float(s.dropna().iloc[-1]), 6),
        "skrajne_zmiany": int((r.abs() > FX_EXTREME).sum()),
    }


def monthly_returns(adj: pd.Series) -> pd.Series:
    m = adj.resample("ME").last()
    return m.pct_change().dropna()


def main() -> None:
    raw = D.latest_raw_dir()
    out = C.OUTPUT_DIR / "validation"
    out.mkdir(parents=True, exist_ok=True)
    flags: list = []

    uni = D.load_universe()
    prices = pd.DataFrame([check_prices(raw, r, flags) for _, r in uni.iterrows()])
    fx = pd.DataFrame([check_fx(raw, c, flags) for c in sorted(set(uni["currency"]) - {"USD"})])

    # Benchmark: URTH vs IWDA.L
    b1 = monthly_returns(D.load_benchmark(raw, C.BENCHMARK)["Adj Close"])
    b2 = monthly_returns(D.load_benchmark(raw, C.BENCHMARK_CHECK)["Adj Close"])
    both = pd.concat([b1.rename("URTH"), b2.rename("IWDA")], axis=1).dropna()
    bench = {
        "miesiace_wspolne": len(both),
        "korelacja_miesieczna": round(both.corr().iloc[0, 1], 4),
        "srednia_roznica_mies_%": round(100 * (both["URTH"] - both["IWDA"]).mean(), 3),
        "odchylenie_roznicy_mies_%": round(100 * (both["URTH"] - both["IWDA"]).std(), 3),
        "URTH_CAGR_%": round(100 * ((1 + both["URTH"]).prod() ** (12 / len(both)) - 1), 2),
        "IWDA_CAGR_%": round(100 * ((1 + both["IWDA"]).prod() ** (12 / len(both)) - 1), 2),
    }

    # Czynniki Frencha
    ff = D.load_french(raw, "developed_3_factors").join(D.load_french(raw, "developed_momentum"), how="outer")
    period = ff.loc[C.START_DATE:"2025-12-31"]
    factors = {
        "pierwszy_miesiac": str(ff.index.min().date()),
        "ostatni_miesiac": str(ff.index.max().date()),
        "kolumny": ", ".join(ff.columns),
        "miesiace_2012_2025": len(period),
        "braki_2012_2025": int(period.isna().sum().sum()),
    }

    flags_df = pd.DataFrame(flags, columns=["ticker", "check", "date", "value", "note"])
    prices.to_csv(out / "validation_prices.csv", index=False)
    fx.to_csv(out / "validation_fx.csv", index=False)
    flags_df.to_csv(out / "validation_flags.csv", index=False)

    lines = [
        "# Raport walidacji danych",
        "",
        f"Dane surowe: `data/raw/{raw.name}/`. Raport wygenerowany skryptem `src/02_validate.py`.",
        "",
        "## Spolki",
        "",
        prices.to_markdown(index=False),
        "",
        "## Kursy walut (USD za 1 jednostke waluty lokalnej)",
        "",
        fx.to_markdown(index=False),
        "",
        "## Benchmark: URTH vs IWDA.L (miesieczne stopy zwrotu)",
        "",
        pd.Series(bench).to_frame("wartosc").to_markdown(),
        "",
        "## Czynniki Famy-Frencha (rynki rozwiniete)",
        "",
        pd.Series(factors).to_frame("wartosc").to_markdown(),
        "",
        f"## Flagi do sprawdzenia ({len(flags_df)})",
        "",
        flags_df.to_markdown(index=False) if len(flags_df) else "Brak flag.",
        "",
    ]
    (out / "validation_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Raport: {out / 'validation_report.md'}")
    print(f"Flag do sprawdzenia: {len(flags_df)}")
    print(flags_df.groupby("check").size().to_string() if len(flags_df) else "")


if __name__ == "__main__":
    main()
