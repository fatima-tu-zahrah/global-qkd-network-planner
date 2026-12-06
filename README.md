# Global QKD Network Planner

Plan a **worldwide quantum key distribution (QKD) network**: should two cities be linked by a **satellite constellation** or by a **terrestrial fibre chain with trusted nodes**?

The planner flies a constellation of LEO quantum satellites over 17 world cities for a full day, including Islamabad, Lahore and Karachi. It uses only the hours when each city is in darkness, and runs a finite-key security analysis on every city–satellite link. It then compares the result with fibre QKD chains that need a trusted node every 80 km.

## Key results

![Constellation](results/constellation_map.png)

24 satellites in a 60°, 500 km Walker constellation (6 planes), 6 December, night-time only, elevation above 20°.

**1. Fibre gives far more key, but only over land and only by trusting many nodes.**

![Key matrix](results/key_matrix.png)

| City pair | Distance | Satellite key/day | Fibre key/day | Fibre trusted nodes |
|---|---|---|---|---|
| Islamabad – Lahore | 266 km | 67 Mbit | 204 Gbit | 4 |
| Islamabad – Karachi | 1,142 km | 49 Mbit | 204 Gbit | 19 |
| Islamabad – Beijing | 3,883 km | 62 Mbit | 204 Gbit | 67 |
| Islamabad – London | 6,035 km | 60 Mbit | 204 Gbit | 105 |
| Islamabad – New York | 11,081 km | 65 Mbit | not possible | - |
| London – New York | 5,570 km | 93 Mbit | not possible | - |
| Tokyo – Sao Paulo | 18,535 km | 32 Mbit | not possible | - |

- **57 of the 136 city pairs** are on different landmasses. Oceans can't host trusted nodes, so **only satellites** can connect them.
- A fibre chain gives ~1000× more key, but every trusted node handles the key in the clear and must be physically secured. Islamabad to London needs **105 trusted nodes**; the satellite route needs **one: the satellite itself**.

![Fibre vs satellite](results/fiber_vs_satellite.png)

**2. Satellite key barely depends on distance.** Two cities 300 km apart and two cities 18,000 km apart get similar daily keys (20–190 Mbit), because the satellite carries the key around the world.

**3. Constellation size and season.**

![Constellation sweep](results/constellation_sweep.png)

| Satellites | Median pair key/day | Worst pair key/day | Pairs with ≥ 1 Mbit/day |
|---|---|---|---|
| 1 | 1.3 Mbit | 0.39 Mbit | 57 % |
| 4 | 9.8 Mbit | 1.6 Mbit | 100 % |
| 8 | 12.5 Mbit | 1.6 Mbit | 100 % |
| 16 | 24.2 Mbit | 7.3 Mbit | 100 % |
| 24 | 43.8 Mbit | 19.7 Mbit | 100 % |
| 48 | 88.4 Mbit | 35.2 Mbit | 100 % |

- **Even 4 satellites** give every city pair at least 1 Mbit of secure key per day
- **Seasons matter**, because QKD only works in darkness. In June, Moscow gets **no key at all**: at 56°N the Sun never drops 12° below the horizon ("white nights"). In December the same city gets the most key of all. Cities near the equator (Singapore, Nairobi) get the same key all year.

## How it works

**Constellation.** Walker-delta constellation (satellites / planes / phasing), circular orbits, two-body motion, rotating spherical Earth, 10 s time steps over 24 hours.

**Visibility.** For each city: elevation and slant range to every satellite, plus the Sun's elevation (approximate solar position for the chosen day). A link is usable when the satellite is above 20° and the Sun is below −12° (nautical twilight).

**Satellite link.** The [CubeSat link-budget model](https://github.com/fatima-tu-zahrah/cubesat-qkd-link-budget): 10 cm transmit telescope, 1 µrad pointing jitter, 100 MHz decoy-state BB84, 60 cm ground telescope with SNSPD detectors, full-moon sky background.

**Satellite key between two cities (trusted-node satellite).** The satellite shares a key K<sub>A</sub> with city A and K<sub>B</sub> with city B on different passes, then broadcasts K<sub>A</sub> ⊕ K<sub>B</sub> so B can recover K<sub>A</sub>. Each city–satellite link pools a full day of passes into one block and uses the [finite-key analysis](https://github.com/fatima-tu-zahrah/finite-key-satellite-qkd) (Lim et al. 2014):

key<sub>AB</sub> = Σ<sub>satellites</sub> min(K<sub>A,s</sub>, K<sub>B,s</sub>)

**Fibre link.** Cities on the same landmass are linked by a fibre chain: route length = 1.4 × great-circle distance, a trusted node every 80 km, 0.2 dB/km fibre, 1 GHz decoy-state BB84 with SNSPDs, and a finite key for a day-long block per hop. The chain's key rate is that of one hop, and the number of trusted nodes is the number of hops minus one.

## Run it

```bash
pip install -r requirements.txt
python plan_network.py          # 24-satellite network: map, key matrix, fibre vs satellite
python constellation_sweep.py   # constellation size and season (takes several minutes)
```

Change cities in `qkdnet/cities.py`, the constellation and hardware in `Scenario` (`qkdnet/planner.py`), and fibre settings in `FiberParams` (`qkdnet/fiber.py`).

## Project structure

```
qkdnet/
  cities.py       ground stations and landmasses
  geometry.py     Walker constellation, Earth rotation, look angles, Sun position
  budget.py       satellite-to-ground link budget and sky background
  finite_key.py   Lim et al. finite-key bounds
  optimize.py     protocol-parameter optimisation
  fiber.py        fibre trusted-node chains
  planner.py      satellite keys per city and per city pair, full network plan
plan_network.py, constellation_sweep.py
```

## Limitations

- **No clouds.** Optical links need clear sky; real networks need several ground stations per city region for weather diversity
- Simple orbits: no J2 drift or drag, and the constellation's position relative to the Sun is fixed rather than optimised
- Assumes the satellite can store keys from many passes and that every pass can be used
- Fibre: fixed node spacing and route factor; real routes depend on geography and existing cables. The comparison counts trusted nodes but not cost.
- The satellite itself is a trusted node. Entanglement-based links (see the [entanglement distribution project](https://github.com/fatima-tu-zahrah/satellite-entanglement-distribution)) can remove that trust, but at much lower key rates.

## References

- S.-K. Liao et al., *Satellite-relayed intercontinental quantum network*, Phys. Rev. Lett. 120, 030501 (2018)
- Y.-A. Chen et al., *An integrated space-to-ground quantum communication network over 4,600 kilometres*, Nature 589, 214–219 (2021)
- C. C. W. Lim et al., *Concise security bounds for practical decoy-state quantum key distribution*, Phys. Rev. A 89, 022307 (2014)
- J. G. Walker, *Satellite constellations*, J. Br. Interplanet. Soc. 37, 559–571 (1984)

## Author

Fatima Tu Zahra, Electrical Engineering undergrad
