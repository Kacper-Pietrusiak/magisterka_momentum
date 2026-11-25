"""Silnik backtestu: sygnal momentum, wybor spolek, wagi, obrot i koszty.

Konwencja czasu (bez look-ahead bias): portfel na miesiac t jest wybierany
na koncu miesiaca t-1 wylacznie z danych dostepnych do tego dnia.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def momentum_signal(returns: pd.DataFrame, lookback: int = 12, skip: int = 1) -> pd.DataFrame:
    """Skumulowana stopa zwrotu z miesiecy t-lookback .. t-skip-1, znana na koncu t-1.

    Dla 12-1: miesiace t-12 .. t-2 (11 miesiecy), ostatni miesiac (t-1) pominiety
    (Asness i in., 2013; Daniel i Moskowitz, 2016). Wartosc w wierszu t to sygnal
    do zbudowania portfela na miesiac t.
    """
    growth = (1 + returns).rolling(lookback - skip).apply(np.prod, raw=True) - 1
    return growth.shift(skip + 1)


def top_fraction_weights(signal: pd.DataFrame, fraction: float = 1 / 3) -> pd.DataFrame:
    """Rowne wagi dla gornej czesci rankingu (domyslnie gorny tercyl), tylko pozycje dlugie."""
    weights = pd.DataFrame(0.0, index=signal.index, columns=signal.columns)
    for t, row in signal.iterrows():
        row = row.dropna()
        if row.empty:
            weights.loc[t] = np.nan
            continue
        n = max(1, int(round(len(row) * fraction)))
        winners = row.sort_values(ascending=False).index[:n]
        weights.loc[t, winners] = 1.0 / n
    return weights


def run_backtest(weights: pd.DataFrame, returns: pd.DataFrame, cost_bps: float,
                 cost_multiplier: pd.Series | None = None) -> pd.DataFrame:
    """Miesieczny backtest z kosztami liczonymi od obrotu.

    Obrot w miesiacu t = suma |w_t - w_(t-1) po zmianie cen| (kupno + sprzedaz).
    Koszt = obrot x koszt jednej strony transakcji. Pierwszy miesiac zawiera zakup calego portfela.
    cost_multiplier pozwala przypisac wyzszy koszt spolkom o mniejszej plynnosci (D13).
    """
    w = weights.dropna(how="all").fillna(0.0)
    r = returns.reindex(index=w.index, columns=w.columns).fillna(0.0)
    mult = (cost_multiplier.reindex(w.columns).fillna(1.0) if cost_multiplier is not None
            else pd.Series(1.0, index=w.columns))
    prev_drift = pd.Series(0.0, index=w.columns)
    rows = []
    for t in w.index:
        target = w.loc[t]
        trades = (target - prev_drift).abs()
        turnover = trades.sum()
        cost = (trades * mult).sum() * cost_bps / 10_000
        gross = float((target * r.loc[t]).sum())
        net = (1 - cost) * (1 + gross) - 1
        grown = target * (1 + r.loc[t])
        prev_drift = grown / grown.sum() if grown.sum() > 0 else target * 0
        rows.append({"month": t, "gross": gross, "net": net, "turnover": turnover, "cost": cost,
                     "n_holdings": int((target > 0).sum())})
    return pd.DataFrame(rows).set_index("month")


def max_drawdown(returns: pd.Series) -> float:
    wealth = (1 + returns).cumprod()
    return float((wealth / wealth.cummax() - 1).min())


def metrics(returns: pd.Series, rf: pd.Series) -> dict:
    """Miary roczne z miesiecznych stop zwrotu."""
    r = returns.dropna()
    ex = r - rf.reindex(r.index).fillna(0.0)
    n = len(r)
    cagr = (1 + r).prod() ** (12 / n) - 1
    vol = r.std() * np.sqrt(12)
    sharpe = ex.mean() / ex.std() * np.sqrt(12) if ex.std() > 0 else np.nan
    return {
        "miesiace": n,
        "CAGR_%": 100 * cagr,
        "zmiennosc_roczna_%": 100 * vol,
        "Sharpe": sharpe,
        "maks_obsuniecie_%": 100 * max_drawdown(r),
        "najgorszy_miesiac_%": 100 * r.min(),
        "skosnosc": r.skew(),
        "kurtoza_nadwyzkowa": r.kurt(),
    }
