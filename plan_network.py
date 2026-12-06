"""Plan a global QKD network for 17 cities with a 24-satellite constellation.

Run:  python plan_network.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

from qkdnet import Scenario, plan_network, Constellation, ground_track, sun_elevation

LANDMASS_COLORS = {"Afro-Eurasia": "#c2410c", "Japan": "#7c3aed", "Australia": "#0d9488",
                   "Americas": "#1d4ed8"}


def main():
    os.makedirs("results", exist_ok=True)
    sc = Scenario()
    r = plan_network(sc)
    cities = r["cities"]
    names = [c.name for c in cities]
    n = len(cities)

    sat, fib, nodes, dist = r["satellite"], r["fiber"], r["trusted_nodes"], r["distance"]
    iu = np.triu_indices(n, 1)
    inter = np.array([cities[a].landmass != cities[b].landmass for a, b in zip(*iu)])

    print(f"Constellation: {sc.constellation.n_sats} satellites, {sc.constellation.n_planes} planes, "
          f"{sc.constellation.inclination_deg:.0f} deg, {sc.constellation.altitude/1e3:.0f} km; "
          f"night-time only, elevation > {sc.min_elevation:.0f} deg, day {sc.day_of_year}")
    print(f"Fibre: trusted node every {80} km, {r['hop_key']/1e9:.0f} Gbit/day per hop\n")
    print(f"City pairs: {len(inter)} total, {inter.sum()} between different landmasses (fibre impossible)")
    print(f"Satellite key per pair per day: median {np.median(sat[iu])/1e6:.1f} Mbit, "
          f"min {sat[iu].min()/1e6:.1f} Mbit ({names[iu[0][np.argmin(sat[iu])]]} - "
          f"{names[iu[1][np.argmin(sat[iu])]]})")
    land = ~inter
    print(f"Fibre chains on the same landmass: {np.nanmin(nodes[iu][land]):.0f} - "
          f"{np.nanmax(nodes[iu][land]):.0f} trusted nodes per pair\n")
    print(f"{'City':14s}{'dark contact':>14s}{'key with network':>20s}")
    for i, c in enumerate(names):
        print(f"{c:14s}{r['contact'][i].sum()/60:11.0f} min{r['city_sat'][i].sum()/1e6:15.1f} Mbit/day")

    # ---------- figure 1: ground tracks, night side, cities ----------
    t = np.arange(0, 3 * 5677, 30.0)                     # ~3 orbits
    pos = sc.constellation.positions_eci(t)
    lat, lon = ground_track(pos, t)
    fig, ax = plt.subplots(figsize=(13, 6))
    glon, glat = np.meshgrid(np.linspace(-180, 180, 361), np.linspace(-90, 90, 181))
    night = sun_elevation(glat, glon, 0.0, sc.day_of_year) < -12
    ax.contourf(glon, glat, night, levels=[0.5, 1.5], colors=["#0b1033"], alpha=0.25)
    for s in range(0, pos.shape[0], 1):
        jumps = np.where(np.abs(np.diff(lon[s])) > 180)[0] + 1
        for seg_lat, seg_lon in zip(np.split(lat[s], jumps), np.split(lon[s], jumps)):
            ax.plot(seg_lon, seg_lat, color="#94a3b8", lw=0.5, alpha=0.6)
    for c in cities:
        ax.plot(c.lon, c.lat, "o", color=LANDMASS_COLORS[c.landmass], ms=7, mec="white")
        ax.annotate(c.name, (c.lon, c.lat), xytext=(4, 4), textcoords="offset points", fontsize=8)
    for lm, col in LANDMASS_COLORS.items():
        ax.plot([], [], "o", color=col, label=lm)
    ax.fill([], [], color="#0b1033", alpha=0.25, label="Night at 00:00 UTC")
    ax.plot([], [], color="#94a3b8", label="Satellite ground tracks (3 orbits)")
    ax.set(xlim=(-180, 180), ylim=(-75, 80), xlabel="Longitude (deg)", ylabel="Latitude (deg)",
           title=f"{sc.constellation.n_sats}-satellite Walker constellation "
                 f"({sc.constellation.inclination_deg:.0f}°, {sc.constellation.altitude/1e3:.0f} km) "
                 f"and ground stations")
    ax.set_xticks(range(-180, 181, 30))
    ax.set_yticks(range(-60, 81, 20))
    ax.grid(alpha=0.3)
    ax.legend(loc="lower left", fontsize=8, ncol=3)
    fig.tight_layout()
    fig.savefig("results/constellation_map.png", dpi=130)

    # ---------- figure 2: key matrix (best option per pair) ----------
    best = np.where(np.isnan(fib), sat, np.fmax(fib, sat))
    np.fill_diagonal(best, np.nan)
    fig, ax = plt.subplots(figsize=(10.5, 9))
    im = ax.imshow(best, norm=LogNorm(vmin=1e7, vmax=1e12), cmap="viridis")
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            txt = f"F{int(nodes[a, b])}" if not np.isnan(fib[a, b]) else "S"
            ax.text(b, a, txt, ha="center", va="center", fontsize=6,
                    color="white" if np.isnan(fib[a, b]) else "black")
    ax.set_xticks(range(n), names, rotation=90, fontsize=8)
    ax.set_yticks(range(n), names, fontsize=8)
    ax.set_title("Best secure key per day for each city pair\n"
                 "S = satellite only (1 trusted node: the satellite)    "
                 "F<n> = fibre chain with n trusted nodes", fontsize=10)
    fig.colorbar(im, ax=ax, label="Secure key per day (bits)", shrink=0.8)
    fig.tight_layout()
    fig.savefig("results/key_matrix.png", dpi=130)

    # ---------- figure 3: fibre vs satellite against distance ----------
    d = dist[iu]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    ax[0].scatter(d[land], fib[iu][land], color="#c2410c", s=14, label="Fibre with trusted nodes")
    ax[0].scatter(d, sat[iu], color="#1d4ed8", s=14, label="Satellite constellation")
    ax[0].scatter(d[inter], sat[iu][inter], facecolors="none", edgecolors="#1d4ed8", s=60,
                  label="Different landmass: satellite only")
    ax[0].set(yscale="log", xlabel="Distance between cities (km)", ylabel="Secure key per day (bits)",
              title="Key per day: fibre vs satellite")
    ax[0].legend(fontsize=8)
    ax[1].scatter(d[land], nodes[iu][land], color="#c2410c", s=14, label="Fibre: trusted nodes needed")
    ax[1].axhline(1, color="#1d4ed8", ls="--", label="Satellite: 1 trusted node (the satellite)")
    ax[1].set(xlabel="Distance between cities (km)", ylabel="Trusted nodes in the chain",
              title="How many locations must be trusted")
    ax[1].legend(fontsize=8)
    for a in ax:
        a.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig("results/fiber_vs_satellite.png", dpi=130)


if __name__ == "__main__":
    main()
