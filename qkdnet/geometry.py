"""Satellite constellation, Earth rotation and day/night over 24 hours.

Simplified two-body model: circular orbits, spherical Earth rotating at a
constant rate, no orbital perturbations. Good enough for planning how often
each city sees a satellite during darkness.
"""
from dataclasses import dataclass
import numpy as np

R_EARTH = 6371e3
GM = 3.986004418e14
OMEGA_EARTH = 7.2921159e-5            # rad/s


@dataclass
class Constellation:
    """Walker-delta constellation i: T/P/F."""
    n_sats: int = 24
    n_planes: int = 6
    phasing: int = 1
    inclination_deg: float = 60.0
    altitude: float = 500e3

    def elements(self):
        per_plane = self.n_sats // self.n_planes
        raan, u0 = [], []
        for p in range(self.n_planes):
            for s in range(per_plane):
                raan.append(2 * np.pi * p / self.n_planes)
                u0.append(2 * np.pi * (s / per_plane + self.phasing * p / self.n_sats))
        return np.array(raan), np.array(u0)

    def positions_eci(self, t):
        """Satellite positions, shape (n_sats, n_times, 3), metres."""
        r = R_EARTH + self.altitude
        n = np.sqrt(GM / r**3)
        raan, u0 = self.elements()
        inc = np.radians(self.inclination_deg)
        u = u0[:, None] + n * t[None, :]
        cO, sO = np.cos(raan)[:, None], np.sin(raan)[:, None]
        x = r * (cO * np.cos(u) - sO * np.sin(u) * np.cos(inc))
        y = r * (sO * np.cos(u) + cO * np.sin(u) * np.cos(inc))
        z = r * (np.sin(u) * np.sin(inc)) * np.ones_like(cO)
        return np.stack([x, y, z], axis=-1)


def city_eci(lat_deg, lon_deg, t):
    """Ground-station position (n_times, 3) in the inertial frame (Earth rotating)."""
    lat, lon = np.radians(lat_deg), np.radians(lon_deg)
    theta = lon + OMEGA_EARTH * t
    return R_EARTH * np.stack([np.cos(lat) * np.cos(theta),
                               np.cos(lat) * np.sin(theta),
                               np.full_like(t, np.sin(lat))], axis=-1)


def look_angles(sat_eci, station_eci):
    """Elevation (deg) and slant range (m) from a station to each satellite."""
    d = sat_eci - station_eci[None, :, :]
    rng = np.linalg.norm(d, axis=-1)
    up = station_eci / np.linalg.norm(station_eci, axis=-1, keepdims=True)
    sin_el = np.sum(d * up[None, :, :], axis=-1) / rng
    return np.degrees(np.arcsin(np.clip(sin_el, -1, 1))), rng


def sun_elevation(lat_deg, lon_deg, t, day_of_year):
    """Approximate Sun elevation (deg) at a city; t is seconds after 00:00 UTC."""
    decl = np.radians(-23.44 * np.cos(2 * np.pi * (day_of_year + 10) / 365))
    subsolar_lon = np.radians(-15.0 * (t / 3600 - 12))
    lat, lon = np.radians(lat_deg), np.radians(lon_deg)
    sin_el = (np.sin(lat) * np.sin(decl)
              + np.cos(lat) * np.cos(decl) * np.cos(lon - subsolar_lon))
    return np.degrees(np.arcsin(sin_el))


def ground_track(sat_eci, t):
    """Sub-satellite latitude and longitude (deg) for plotting."""
    x, y, z = sat_eci[..., 0], sat_eci[..., 1], sat_eci[..., 2]
    lat = np.degrees(np.arctan2(z, np.hypot(x, y)))
    lon = np.degrees(np.arctan2(y, x) - OMEGA_EARTH * t)
    return lat, (lon + 180) % 360 - 180
