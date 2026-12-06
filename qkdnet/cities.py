"""Ground stations: major cities, their coordinates and which landmass they sit on.

Cities on the same landmass can in principle be linked by a terrestrial fibre
chain with trusted nodes every ~80 km. Oceans cannot host trusted nodes, so
cities on different landmasses can only be linked through space.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class City:
    name: str
    lat: float      # degrees
    lon: float      # degrees
    landmass: str


CITIES = [
    City("Islamabad", 33.68, 73.05, "Afro-Eurasia"),
    City("Lahore", 31.55, 74.34, "Afro-Eurasia"),
    City("Karachi", 24.86, 67.01, "Afro-Eurasia"),
    City("Delhi", 28.61, 77.21, "Afro-Eurasia"),
    City("Dubai", 25.20, 55.27, "Afro-Eurasia"),
    City("Istanbul", 41.01, 28.98, "Afro-Eurasia"),
    City("Moscow", 55.76, 37.62, "Afro-Eurasia"),
    City("Paris", 48.86, 2.35, "Afro-Eurasia"),
    City("London", 51.51, -0.13, "Afro-Eurasia"),   # Channel Tunnel: short fibre hop
    City("Beijing", 39.90, 116.40, "Afro-Eurasia"),
    City("Singapore", 1.35, 103.82, "Afro-Eurasia"),
    City("Nairobi", -1.29, 36.82, "Afro-Eurasia"),
    City("Johannesburg", -26.20, 28.05, "Afro-Eurasia"),
    City("Tokyo", 35.68, 139.69, "Japan"),
    City("Sydney", -33.87, 151.21, "Australia"),
    City("New York", 40.71, -74.01, "Americas"),
    City("Sao Paulo", -23.55, -46.63, "Americas"),
]
