"""Krok 4: pilotaz - wariant bazowy (momentum 12-1, gorny tercyl, rowne wagi, long-only)
na OKRESIE PROJEKTOWYM (config.DESIGN_START - config.DESIGN_END) wzgledem MSCI World (URTH).

Cel pilotazu: sprawdzic dane i kod oraz wielkosc obrotu i kosztow.
Holdout (2022-2025) NIE jest uzywany.

Uruchomienie:
    python src/04_pilot.py
Wynik: output/pilot/
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402
import strategy as S  # noqa: E402

COST_SCENARIOS_BPS = [0, 10, 25, 50]                     # koszt jednej strony transakcji
ILLIQUID = {"LPE.PA": 2.0, "AMB.WA": 2.0, "CSW-A.TO": 2.0}  # D13: podwojony koszt


def main() -> None:
    p = C.PROCESSED_DIR
    rets = pd.read_csv(p / "returns_usd_monthly.csv", index_col=0, parse_dates=True)
    bench = pd.read_csv(p / "benchmark_monthly.csv", index_col=0, parse_dates=True)[C.BENCHMARK]
    rf = pd.read_csv(p / "factors_monthly.csv", index_col=0, parse_dates=True)["RF"]

    design = slice(C.DESIGN_START, C.DESIGN_END)
    signal = S.momentum_signal(rets, lookback=12, skip=1)
    weights = S.top_fraction_weights(signal.loc[design], fraction=1 / 3)
    assert weights.index.max() <= pd.Timestamp(C.DESIGN_END) + pd.offsets.MonthEnd(0), "holdout uzyty!"

    out = C.OUTPUT_DIR / "pilot"
    out.mkdir(parents=True, exist_ok=True)
    mult = pd.Series(ILLIQUID)

    results, table = {}, []
    for c in COST_SCENARIOS_BPS:
        bt = S.run_backtest(weights, rets, cost_bps=c, cost_multiplier=mult)
        results[c] = bt
        m = S.metrics(bt["net"], rf)
        m.update({"portfel": f"Momentum 12-1, koszt {c} pb", "sredni_obrot_mies_%": 100 * bt["turnover"].iloc[1:].mean()})
        table.append(m)
    b = bench.loc[design]
    mb = S.metrics(b, rf)
    mb.update({"portfel": "MSCI World (URTH)", "sredni_obrot_mies_%": 0.0})
    table.append(mb)

    cols = ["portfel", "miesiace", "CAGR_%", "zmiennosc_roczna_%", "Sharpe", "maks_obsuniecie_%",
            "najgorszy_miesiac_%", "skosnosc", "kurtoza_nadwyzkowa", "sredni_obrot_mies_%"]
    tab = pd.DataFrame(table)[cols].round(3)
    tab.to_csv(out / "pilot_metrics.csv", index=False)

    base = results[25]
    monthly = pd.DataFrame({"strategia_brutto": base["gross"], "strategia_netto_25pb": base["net"],
                            "MSCI_World": b, "obrot": base["turnover"], "liczba_spolek": base["n_holdings"]})
    monthly.to_csv(out / "pilot_monthly.csv", index_label="month")
    holdings = weights.apply(lambda row: ", ".join(row[row > 0].index), axis=1).rename("spolki")
    holdings.to_csv(out / "pilot_holdings.csv", index_label="month")

    # Wykres krzywej kapitalu
    fig, ax = plt.subplots(figsize=(9, 4.5))
    (1 + b).cumprod().plot(ax=ax, label="MSCI World (URTH)", color="#4b5563")
    (1 + results[0]["net"]).cumprod().plot(ax=ax, label="Momentum 12-1 brutto", color="#2563eb", linestyle="--")
    (1 + results[25]["net"]).cumprod().plot(ax=ax, label="Momentum 12-1, koszt 25 pb", color="#2563eb")
    ax.set_title("Pilotaz: wariant bazowy vs MSCI World, okres projektowy 2016-2021 (USD)")
    ax.set_ylabel("Wartosc 1 USD")
    ax.set_xlabel("")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "pilot_equity.png", dpi=150)

    excess = base["net"] - b

    # Diagnostyka (nie benchmark): skad pochodzi wynik
    freq = (weights > 0).mean().mul(100).round(0).sort_values(ascending=False)
    contrib = (weights * rets.loc[design]).sum().sort_values(ascending=False)
    diag = pd.DataFrame({"miesiace_w_portfelu_%": freq, "suma_wkladow_mies_%": (100 * contrib).round(1)})
    diag = diag.sort_values("suma_wkladow_mies_%", ascending=False)
    diag.to_csv(out / "pilot_concentration.csv", index_label="ticker")
    ew = S.metrics(rets.loc[design].mean(axis=1), rf)
    top3 = list(diag.index[:3])
    w_ex = S.top_fraction_weights(signal.loc[design, [c for c in rets.columns if c not in top3]], 1 / 3)
    ex = S.metrics(S.run_backtest(w_ex, rets, 25, mult)["net"], rf)
    diag_tab = pd.DataFrame([
        {"portfel": "Rowne wagi, wszystkie 23 spolki (tylko diagnostyka)", "CAGR_%": ew["CAGR_%"], "Sharpe": ew["Sharpe"]},
        {"portfel": f"Momentum 12-1, 25 pb, bez {', '.join(top3)}", "CAGR_%": ex["CAGR_%"], "Sharpe": ex["Sharpe"]},
    ]).round(3)
    lines = [
        "# Pilotaz: wariant bazowy na okresie projektowym",
        "",
        f"Okres: {C.DESIGN_START} - {C.DESIGN_END} (holdout {C.HOLDOUT_START} - {C.HOLDOUT_END} nieuzywany).",
        "Strategia: ranking 12-1, gorny tercyl (8 z 23 spolek), rowne wagi, rebalancing miesieczny, long-only, USD.",
        "Koszt jednej strony transakcji wg scenariusza; spolki o nizszej plynnosci (LPE.PA, AMB.WA, CSW-A.TO) x2 (D13).",
        "",
        "## Wyniki",
        "",
        tab.to_markdown(index=False),
        "",
        f"Miesiace, w ktorych strategia (25 pb) pobila MSCI World: {int((excess > 0).sum())} z {len(excess)}.",
        "",
        "Wykres: `pilot_equity.png`; miesieczne wyniki: `pilot_monthly.csv`; sklad portfela: `pilot_holdings.csv`.",
        "",
        "## Diagnostyka: skad pochodzi wynik (nie benchmark)",
        "",
        "Najwiekszy wklad spolek (suma miesiecznych wkladow do stopy zwrotu portfela):",
        "",
        diag.head(8).to_markdown(),
        "",
        diag_tab.to_markdown(index=False),
        "",
        "Portfel rownowazony wszystkich spolek pokazuje, jaka czesc przewagi nad MSCI World to wynik sektora,",
        "a nie wyboru spolek. Wariant bez trzech spolek o najwiekszym wkladzie pokazuje wrazliwosc na pojedyncze spolki.",
        "",
        "Pilotaz nie jest testem hipotez: sluzy sprawdzeniu danych i kodu. Testy istotnosci (Ledoit i Wolf, 2008;",
        "alfa, DSR) sa czescia etapu wynikow.",
        "",
    ]
    (out / "pilot_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(tab.to_string(index=False))
    print(f"\nRaport: {out / 'pilot_report.md'}")


if __name__ == "__main__":
    main()
