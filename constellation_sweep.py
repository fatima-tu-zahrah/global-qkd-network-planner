"""How many satellites does a global QKD network need?

Run:  python constellation_sweep.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from qkdnet import Scenario, Constellation, satellite_keys, CITIES

SIZES = [(1, 1), (4, 2), (8, 4), (16, 4), (24, 6), (48, 8)]      # (satellites, planes)
TARGET = 1e6                                                       # bits per day


def pair_keys(k):
    n = k.shape[0]
    iu = np.triu_indices(n, 1)
    return np.array([np.minimum(k[a], k[b]).sum() for a, b in zip(*iu)]), iu


def main():
    os.makedirs("results", exist_ok=True)
    n_sats, median, worst, frac = [], [], [], []
    print(f"{'Satellites':>10} {'median pair key':>16} {'worst pair':>12} {'pairs >= 1 Mbit/day':>20}")
    for ns, npl in SIZES:
        sc = Scenario(constellation=Constellation(n_sats=ns, n_planes=npl))
        k, _ = satellite_keys(sc)
        pk, _ = pair_keys(k)
        n_sats.append(ns)
        median.append(np.median(pk) / 1e6)
        worst.append(pk.min() / 1e6)
        frac.append(100 * np.mean(pk >= TARGET))
        print(f"{ns:>10} {median[-1]:>12.1f} Mbit {worst[-1]:>7.2f} Mbit {frac[-1]:>18.0f} %")

    # season: same 24-satellite constellation in June vs December
    print("\nSeason (24 satellites): key with the network per city, Mbit/day")
    season = {}
    for label, doy in [("June (day 172)", 172), ("December (day 340)", 340)]:
        k, _ = satellite_keys(Scenario(day_of_year=doy))
        season[label] = k.sum(axis=1) / 1e6
    print(f"{'City':14s}" + "".join(f"{l:>20s}" for l in season))
    for i, c in enumerate(CITIES):
        print(f"{c.name:14s}" + "".join(f"{v[i]:>20.1f}" for v in season.values()))

    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    ax[0].plot(n_sats, median, "o-", color="#1d4ed8", label="Median city pair")
    ax[0].plot(n_sats, worst, "s-", color="#c2410c", label="Worst city pair")
    ax[0].set(xscale="log", yscale="log", xlabel="Number of satellites",
              ylabel="Secure key per day (Mbit)", title="Daily key between city pairs vs constellation size")
    ax[0].set_xticks(n_sats, [str(x) for x in n_sats])
    ax2 = ax[0].twinx()
    ax2.plot(n_sats, frac, "d--", color="#0d9488", label="Pairs with ≥ 1 Mbit/day")
    ax2.set_ylabel("Pairs with ≥ 1 Mbit/day (%)")
    ax2.set_ylim(0, 105)
    lines = ax[0].get_lines() + ax2.get_lines()
    ax[0].legend(lines, [l.get_label() for l in lines], fontsize=8, loc="upper left")

    x = np.arange(len(CITIES))
    w = 0.4
    for i, ((label, vals), col) in enumerate(zip(season.items(), ["#f59e0b", "#1e3a8a"])):
        ax[1].bar(x + (i - 0.5) * w, vals, w, color=col, label=label)
    ax[1].set_xticks(x, [c.name for c in CITIES], rotation=75, fontsize=8)
    ax[1].set(ylabel="Key with the network (Mbit/day)",
              title="Season matters: QKD only works in darkness")
    ax[1].legend()
    for a in ax:
        a.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig("results/constellation_sweep.png", dpi=130)


if __name__ == "__main__":
    main()
