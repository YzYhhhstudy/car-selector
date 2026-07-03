<div align="right">English | <a href="./README.zh-CN.md">简体中文</a></div>

# ◈ AUTOSCAN · Cyberpunk Car-Picker Terminal

A car comparison tool styled as a retro CRT terminal: filter and rank China-market cars by
budget, energy type, fuel consumption, torsional rigidity and taxi-fleet popularity —
quickly shortlist candidates in the ¥100k class.

> Visuals homage old CRT terminals: scanlines + breathing neon glow (cyan 7 s / magenta 11 s,
> phase-shifted), Orbitron + Share Tech Mono typography.

## Features

- 🎛 **Multi-dimensional filters**: hybrid / petrol toggle, landed-price range slider
  (¥30–150k, ¥5k steps), taxi-fleet-model switch, torsional-rigidity threshold
- 📊 **Sorting**: price / fuel consumption / rigidity, ascending or descending
- 🚕 **Taxi-fleet badges**: models favored by ride-hailing & taxi fleets (Qin, Emgrand, Sylphy,
  Corolla…) — cars that fleets keep for years tend to be durable and cheap to run
- 💾 **Local database**: `data.js` holds model / brand / type / landed price / real-world fuel use /
  rigidity / license requirement / notes — edit freely
- 🕷 **Companion crawler** (`crawler/`, Python): scrapes car-listing sites using the thresholds in
  `config.py` (price caps, fuel caps, min rigidity, EV exclusion); `crawler.html` offers a
  browser-based entry
- 🖥 Terminal dashboard: live clock, match counter, system status lights

## Run

The main page is dependency-free:

```bash
open index.html
```

Crawler (optional, to refresh data):

```bash
cd crawler
pip install -r requirements.txt
python multi_scraper.py
```

## Data notes

- **Landed price**: estimated on-the-road price incl. tax/insurance — reference only
- **Real-world fuel use**: hybrid consumption with a depleted battery (closer to reality than
  official combined figures)
- **Torsional rigidity**: kN·m/°, rough proxy for body stiffness, from public tests (some estimated)

## Roadmap

- [ ] Live data API / scheduled crawler refresh
- [ ] Side-by-side comparison of starred models
- [ ] Resale value & maintenance cost dimensions
- [ ] Mobile layout

## License

MIT
