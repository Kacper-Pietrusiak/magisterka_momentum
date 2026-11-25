"""Krok 5: stopy zwrotu wedlug grup produktowych (piwo, wino, alkohole mocne).

Na OKRESIE PROJEKTOWYM (config.DESIGN_START - config.DESIGN_END):
  1. portfel kazdej grupy z rownymi wagami, rebalancing miesieczny, USD - miary i stopy roczne,
  2. udzial kazdej grupy w portfelu wariantu bazowego (momentum 12-1) i jej wklad do wyniku.
Przypisanie spolek do grup: kolumna "grupa" w config/universe.csv (D19).
Holdout (2022-2025) NIE jest uzywany; pelny okres liczy sie w etapie wynikow.

Uruchomienie:
    python src/05_segments.py
Wynik: output/segments/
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
import data_io as D  # noqa: E402
import strategy as S  # noqa: E402

GROUPS = ["piwo", "wino", "alkohole mocne"]
COLORS = {"piwo": "#d97706", "wino": "#9f1239", "alkohole mocne": "#2563eb",
          "wszystkie 23 spolki": "#111827", "MSCI World (URTH)": "#6b7280"}


def main() -> None:
    p = C.PROCESSED_DIR
    rets = pd.read_csv(p / "returns_usd_monthly.csv", index_col=0, parse_dates=True)
    bench = pd.read_csv(p / "benchmark_monthly.csv", index_col=0, parse_dates=True)[C.BENCHMARK]
    rf = pd.read_csv(p / "factors_monthly.csv", index_col=0, parse_dates=True)["RF"]
    uni = D.load_universe()
    group_of = uni.set_index("ticker")["grupa"]

    design = slice(C.DESIGN_START, C.DESIGN_END)
    r = rets.loc[design]
    out = C.OUTPUT_DIR / "segments"
    out.mkdir(parents=True, exist_ok=True)

    # 1. Portfele grup z rownymi wagami
    series = {g: r[group_of[group_of == g].index].mean(axis=1) for g in GROUPS}
    series["wszystkie 23 spolki"] = r.mean(axis=1)
    series["MSCI World (URTH)"] = bench.loc[design]
    monthly = pd.DataFrame(series)
    monthly.to_csv(out / "segments_monthly.csv", index_label="month")

    rows = []
    for name, s in monthly.items():
        m = S.metrics(s, rf)
        m["portfel"] = name
        m["liczba_spolek"] = int((group_of == name).sum()) if name in GROUPS else (len(uni) if name.startswith("wszystkie") else "")
        rows.append(m)
    cols = ["portfel", "liczba_spolek", "miesiace", "CAGR_%", "zmiennosc_roczna_%", "Sharpe",
            "maks_obsuniecie_%", "najgorszy_miesiac_%"]
    metrics = pd.DataFrame(rows)[cols].round(3)
    metrics.to_csv(out / "segments_metrics.csv", index=False)

    yearly = ((1 + monthly).groupby(monthly.index.year).prod() - 1).mul(100).round(1)
    yearly.index.name = "rok"
    yearly.to_csv(out / "segments_yearly_%.csv")

    # 2. Grupy w portfelu momentum (wariant bazowy)
    signal = S.momentum_signal(rets, lookback=12, skip=1)
    weights = S.top_fraction_weights(signal.loc[design], fraction=1 / 3)
    assert weights.index.max() <= pd.Timestamp(C.DESIGN_END) + pd.offsets.MonthEnd(0), "holdout uzyty!"
    w_group = weights.T.groupby(group_of).sum().T.reindex(columns=GROUPS)
    contrib = (weights * r).T.groupby(group_of).sum().T.reindex(columns=GROUPS)
    in_portfolio = pd.DataFrame({
        "sredni_udzial_w_portfelu_%": (100 * w_group.mean()).round(1),
        "udzial_grupy_w_probie_%": (100 * group_of.value_counts(normalize=True)).reindex(GROUPS).round(1),
        "suma_wkladow_mies_%": (100 * contrib.sum()).round(1),
    })
    in_portfolio.index.name = "grupa"
    in_portfolio.to_csv(out / "segments_in_momentum.csv")
    w_group.to_csv(out / "segments_weights_monthly.csv", index_label="month")

    # Wykresy
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for name in monthly.columns:
        (1 + monthly[name]).cumprod().plot(ax=ax, label=name, color=COLORS[name],
                                           linewidth=2.2 if name in GROUPS else 1.4,
                                           linestyle="-" if name in GROUPS else "--")
    ax.set_title("Grupy produktowe, rowne wagi, okres projektowy 2016-2021 (USD)")
    ax.set_ylabel("Wartosc 1 USD")
    ax.set_xlabel("")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "segments_equity.png", dpi=150)

    fig, ax = plt.subplots(figsize=(9, 4))
    (100 * w_group).plot.area(ax=ax, color=[COLORS[g] for g in GROUPS], alpha=0.85, linewidth=0)
    ax.set_title("Udzial grup w portfelu momentum 12-1 (okres projektowy)")
    ax.set_ylabel("% portfela")
    ax.set_xlabel("")
    ax.set_ylim(0, 100)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out / "segments_in_momentum.png", dpi=150)

    lines = [
        "# Stopy zwrotu wedlug grup produktowych",
        "",
        f"Okres projektowy {C.DESIGN_START} - {C.DESIGN_END}, USD, portfele z rownymi wagami i miesiecznym rebalancingiem,",
        "bez kosztow transakcyjnych (to opis sektora, nie strategia). Przypisanie do grup: D19.",
        "",
        "## Miary",
        "",
        metrics.to_markdown(index=False),
        "",
        "## Stopy zwrotu w poszczegolnych latach (%)",
        "",
        yearly.to_markdown(),
        "",
        "## Grupy w portfelu momentum 12-1",
        "",
        in_portfolio.to_markdown(),
        "",
        "Sredni udzial w portfelu wiekszy niz udzial w probie oznacza, ze momentum czesciej wybieralo te grupe.",
        "Wykresy: `segments_equity.png`, `segments_in_momentum.png`.",
        "",
    ]
    (out / "segments_report.md").write_text("\n".join(lines), encoding="utf-8")
    print(metrics.to_string(index=False))
    print()
    print(yearly.to_string())
    print()
    print(in_portfolio.to_string())


if __name__ == "__main__":
    main()
