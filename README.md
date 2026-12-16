# Global QKD Network Planner

This project plans a worldwide quantum key distribution (QKD) network. For each pair of cities, it compares two options: a constellation of quantum satellites, or a fibre chain with a trusted node every 80 km.

The planner simulates a satellite constellation over 17 cities for 24 hours, including Islamabad, Lahore and Karachi. It uses only the hours of darkness at each city and applies a finite-key security analysis to every city–satellite link.

![Satellite versus fibre](docs/images/overview.svg)

## What it does

1. Simulates a Walker constellation of low-orbit satellites for one day.
2. Finds every pass over each city at night above 20° elevation.
3. Calculates the secure key for each city–satellite link.
4. Calculates the key between every pair of cities through the satellites.
5. Compares the result with a fibre chain of trusted nodes.

## Results

Settings: 24 satellites in 6 planes, 60° inclination, 500 km altitude, 6 December, night only.

**Figure 1.** The constellation and the 17 cities.

![Constellation map](results/constellation_map.png)

### 1. Fibre gives more key, but only over land and with many trusted nodes

| City pair | Distance | Satellite key per day | Fibre key per day | Fibre trusted nodes |
|---|---|---|---|---|
| Islamabad – Lahore | 266 km | 67 Mbit | 204 Gbit | 4 |
| Islamabad – Karachi | 1,142 km | 49 Mbit | 204 Gbit | 19 |
| Islamabad – Beijing | 3,883 km | 62 Mbit | 204 Gbit | 67 |
| Islamabad – London | 6,035 km | 60 Mbit | 204 Gbit | 105 |
| Islamabad – New York | 11,081 km | 65 Mbit | not possible | – |
| London – New York | 5,570 km | 93 Mbit | not possible | – |
| Tokyo – Sao Paulo | 18,535 km | 32 Mbit | not possible | – |

- 57 of the 136 city pairs are on different continents. Trusted nodes cannot be placed in the ocean, so only satellites can connect these pairs.
- Fibre gives about 1,000 times more key, but every trusted node can read the key and must be guarded. Islamabad to London needs 105 trusted nodes by fibre and one (the satellite) by satellite.

**Figure 2.** Secure key per day for every pair of cities.

![Key matrix](results/key_matrix.png)

**Figure 3.** Satellite key and fibre key against distance.

![Fibre versus satellite](results/fiber_vs_satellite.png)

### 2. Satellite key does not depend much on distance

Cities 300 km apart and cities 18,000 km apart receive similar daily keys (20 to 190 Mbit), because the satellite carries the key around the world.

### 3. Number of satellites and season

| Satellites | Median key per pair per day | Lowest key per pair per day | Pairs with at least 1 Mbit per day |
|---|---|---|---|
| 1 | 1.3 Mbit | 0.39 Mbit | 57 % |
| 4 | 9.8 Mbit | 1.6 Mbit | 100 % |
| 8 | 12.5 Mbit | 1.6 Mbit | 100 % |
| 16 | 24.2 Mbit | 7.3 Mbit | 100 % |
| 24 | 43.8 Mbit | 19.7 Mbit | 100 % |
| 48 | 88.4 Mbit | 35.2 Mbit | 100 % |

**Figure 4.** Key against constellation size, and key per city in June and December.

![Constellation sweep](results/constellation_sweep.png)

- Four satellites are enough to give every city pair at least 1 Mbit per day.
- The season matters because QKD works only in darkness. In June, Moscow (56° N) gets no key, because the Sun never goes 12° below the horizon. In December, Moscow gets the most key of all cities. Cities near the equator, such as Singapore and Nairobi, get the same key all year.

## Method

| Part | Model |
|---|---|
| Constellation | Walker-delta, circular orbits, rotating Earth, 10 s time steps over 24 hours |
| Visibility | Satellite above 20° and Sun below −12° |
| Satellite link | 10 cm transmit telescope, 1 µrad pointing jitter, 100 MHz decoy-state BB84, 60 cm ground telescope with SNSPDs, full-moon sky |
| Key between two cities | The satellite shares key K<sub>A</sub> with city A and K<sub>B</sub> with city B, then sends K<sub>A</sub> ⊕ K<sub>B</sub>. Key<sub>AB</sub> = Σ<sub>satellites</sub> min(K<sub>A</sub>, K<sub>B</sub>) |
| Finite key | One day of passes per link forms one block (Lim et al., 2014) |
| Fibre | Route length 1.4 × distance, a trusted node every 80 km, 0.2 dB/km, 1 GHz decoy-state BB84 with SNSPDs |

## How to run

```bash
pip install -r requirements.txt
python plan_network.py          # 24-satellite network: map, key matrix, fibre comparison
python constellation_sweep.py   # constellation size and season (several minutes)
```

Cities are in `qkdnet/cities.py`. Constellation and hardware settings are in `Scenario` in `qkdnet/planner.py`. Fibre settings are in `FiberParams` in `qkdnet/fiber.py`.

## Files

| File | Purpose |
|---|---|
| `qkdnet/cities.py` | Cities and continents |
| `qkdnet/geometry.py` | Constellation, Earth rotation, look angles, Sun position |
| `qkdnet/budget.py` | Satellite link budget and sky background |
| `qkdnet/finite_key.py` | Finite-key bounds |
| `qkdnet/optimize.py` | Protocol-setting optimisation |
| `qkdnet/fiber.py` | Fibre trusted-node chains |
| `qkdnet/planner.py` | Keys per city and per city pair |

## Limitations

- No clouds. A real network needs several ground stations per region for bad weather.
- Simple orbits: no drag or J2 drift.
- Assumes the satellite can store keys from many passes.
- Fibre routes use a fixed node spacing. Cost is not compared.
- The satellite is a trusted node. Entanglement-based links can remove this trust, but give much less key.

## Related projects

- [CubeSat QKD Payload Link Budget Tool](https://github.com/fatima-tu-zahrah/cubesat-qkd-link-budget)
- [Finite-Key Security Analysis](https://github.com/fatima-tu-zahrah/finite-key-satellite-qkd)
- [Satellite Entanglement Distribution](https://github.com/fatima-tu-zahrah/satellite-entanglement-distribution)

## References

1. S.-K. Liao et al., *Satellite-relayed intercontinental quantum network*, Phys. Rev. Lett. 120, 030501 (2018).
2. Y.-A. Chen et al., *An integrated space-to-ground quantum communication network over 4,600 kilometres*, Nature 589, 214–219 (2021).
3. C. C. W. Lim et al., *Concise security bounds for practical decoy-state quantum key distribution*, Phys. Rev. A 89, 022307 (2014).
4. J. G. Walker, *Satellite constellations*, J. Br. Interplanet. Soc. 37, 559–571 (1984).

## Author

Fatima Tu Zahra, Electrical Engineering undergraduate, Namal University.
