"""Plan a global QKD network: satellite constellation vs fibre trusted-node chains.

Satellite links work as a trusted-node satellite (the scheme Micius used for
its intercontinental key exchange): during the day the satellite builds a key
K_A with city A on one pass and a key K_B with city B on another. It then
broadcasts K_A XOR K_B, from which B recovers K_A. The pair's daily key is
limited by the smaller of the two:  key_AB = sum over satellites of min(K_As, K_Bs).

Only darkness is used (Sun below -12 degrees at the city) and only elevations
above the mask, with all of one day's data for a city-satellite link pooled
into a single finite-key block.
"""
from dataclasses import dataclass, field
import numpy as np

from .cities import CITIES
from .geometry import Constellation, city_eci, look_angles, sun_elevation
from .budget import Payload, GroundStation, DETECTORS, SKY, link_budget, background
from .finite_key import SystemParams
from .optimize import optimize_protocol
from .fiber import FiberParams, fiber_link, hop_key_per_day, great_circle_km


@dataclass
class Scenario:
    constellation: Constellation = field(default_factory=Constellation)
    payload: Payload = field(default_factory=lambda: Payload(aperture=0.10, pointing_jitter=1e-6,
                                                              pointing_bias=0.5e-6))
    ground: GroundStation = field(default_factory=lambda: GroundStation(
        aperture=0.6, detector=DETECTORS["SNSPD"], sky_radiance=SKY["Full-moon night"]))
    min_elevation: float = 20.0
    sun_limit: float = -12.0          # nautical twilight
    day_of_year: int = 340            # 6 December
    dt: float = 10.0                  # s


def satellite_keys(sc: Scenario, cities=CITIES):
    """Finite key per day (bits) between every city and every satellite: (n_cities, n_sats)."""
    t = np.arange(0, 86400, sc.dt)
    sats = sc.constellation.positions_eci(t)
    y0 = background(sc.payload, sc.ground)["y0"]
    sys_ = SystemParams(y0=y0)
    keys = np.zeros((len(cities), sats.shape[0]))
    contact = np.zeros_like(keys)
    for i, c in enumerate(cities):
        el, rng = look_angles(sats, city_eci(c.lat, c.lon, t))
        dark = sun_elevation(c.lat, c.lon, t, sc.day_of_year) < sc.sun_limit
        for s in range(sats.shape[0]):
            use = (el[s] >= sc.min_elevation) & dark
            if not use.any():
                continue
            contact[i, s] = use.sum() * sc.dt
            _, eta = link_budget(sc.payload, sc.ground, rng[s, use], el[s, use])
            keys[i, s], _ = optimize_protocol(eta, sc.payload.rep_rate * sc.dt, sys_)
    return keys, contact


def plan_network(sc: Scenario = None, cities=CITIES, fp: FiberParams = FiberParams()):
    """Daily key for every city pair via satellite and via fibre."""
    sc = sc or Scenario()
    k_city_sat, contact = satellite_keys(sc, cities)
    hop_key = hop_key_per_day(fp)
    n = len(cities)
    sat = np.zeros((n, n))
    fib = np.full((n, n), np.nan)
    nodes = np.full((n, n), np.nan)
    dist = np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            sat[a, b] = np.minimum(k_city_sat[a], k_city_sat[b]).sum()
            dist[a, b] = great_circle_km(cities[a].lat, cities[a].lon, cities[b].lat, cities[b].lon)
            f = fiber_link(cities[a], cities[b], fp, hop_key)
            if f:
                fib[a, b] = f["key_per_day"]
                nodes[a, b] = f["trusted_nodes"]
    return dict(cities=cities, satellite=sat, fiber=fib, trusted_nodes=nodes, distance=dist,
                city_sat=k_city_sat, contact=contact, hop_key=hop_key)
