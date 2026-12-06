"""Terrestrial fibre QKD with trusted nodes.

Photons in fibre are lost exponentially (~0.2 dB/km), so a single QKD link
reaches only ~100-200 km at useful rates. Longer distances use a chain of
trusted nodes: each hop makes its own key and the nodes relay the final key
hop by hop. Every node sees the key, so every node must be trusted.
"""
from dataclasses import dataclass
import numpy as np

from .finite_key import SystemParams
from .optimize import optimize_protocol

R_EARTH_KM = 6371.0


@dataclass
class FiberParams:
    attenuation_db_km: float = 0.2
    hop_km: float = 80.0           # distance between trusted nodes
    route_factor: float = 1.4      # real cable routes are longer than the great circle
    rep_rate: float = 1e9          # modern fibre QKD systems run at ~1 GHz
    eta_receiver: float = 0.6      # receiver optics
    eta_detector: float = 0.8      # SNSPD
    y0: float = 1e-7
    e_misalign: float = 0.01


def great_circle_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(lon2 - lon1)
    c = np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl)
    return R_EARTH_KM * np.arccos(np.clip(c, -1, 1))


def hop_key_per_day(fp: FiberParams = FiberParams(), hop_km=None):
    """Finite-key secure bits per day over one fibre hop (data pooled over 24 h)."""
    L = fp.hop_km if hop_km is None else hop_km
    eta = 10 ** (-fp.attenuation_db_km * L / 10) * fp.eta_receiver * fp.eta_detector
    key, _ = optimize_protocol(eta, fp.rep_rate * 86400,
                               SystemParams(y0=fp.y0, e_misalign=fp.e_misalign))
    return key


def fiber_link(city_a, city_b, fp: FiberParams = FiberParams(), hop_key=None):
    """Key per day and number of trusted nodes for a fibre chain (None if impossible)."""
    if city_a.landmass != city_b.landmass:
        return None
    route = fp.route_factor * great_circle_km(city_a.lat, city_a.lon, city_b.lat, city_b.lon)
    hops = max(int(np.ceil(route / fp.hop_km)), 1)
    key = hop_key if hop_key is not None else hop_key_per_day(fp)
    return dict(key_per_day=key, trusted_nodes=hops - 1, route_km=route)
