<div align="center">

<img src="./docs/banner.svg" alt="AeroTrack — Live Weather Tracker Banner" width="100%" />

<br />

# 🌤️ AeroTrack — Live Weather Tracker

### **[🚀 Live Demo → https://live-weather-tracker.vercel.app/](https://live-weather-tracker.vercel.app/)**

[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://live-weather-tracker.vercel.app/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB?style=for-the-badge&logo=react&logoColor=0b1220)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-8.0-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev/)
[![Leaflet](https://img.shields.io/badge/Leaflet-1.9-199900?style=for-the-badge&logo=leaflet&logoColor=white)](https://leafletjs.com/)
[![Open-Meteo](https://img.shields.io/badge/API-Open--Meteo-ff7675?style=for-the-badge)](https://open-meteo.com/)

*Track live global weather conditions, explore interactive multi-layer maps, inspect hourly & 10-day extended forecasts, and analyze 30-day historical weather trends inside a responsive glassmorphic dashboard.*

[🌐 Open Live App](https://live-weather-tracker.vercel.app/) · [📸 Screenshots](#-screenshots) · [✨ Features](#-features) · [🛠️ Tech Stack](#️-tech-stack) · [🚀 Getting Started](#-getting-started) · [🖥️ Desktop Edition](#️-companion-desktop-app-pyqt6)

</div>

---

## 🌐 Live Deployment

> **Try it right now:** **[https://live-weather-tracker.vercel.app/](https://live-weather-tracker.vercel.app/)**
>
> Hosted on **Vercel** with automatic edge delivery, HTTPS, and zero API keys required.

---

## 📸 Screenshots

### 1. Live Weather Dashboard & Satellite Map View
Real-time conditions for **Tokyo, Japan** overlaid with animated drizzle particles, a frosted-glass weather summary card, 6 atmospheric metric cards, city search, and a high-resolution **Esri Satellite** map with a pulsing location marker.

<p align="center">
  <img src="./docs/screenshots/01-hero-dashboard.png" alt="AeroTrack Live Weather Dashboard with Satellite Map" width="96%" />
</p>

### 2. Hourly Forecast, 30-Day Historical Trends & Dark Map
Horizontal **24-hour forecast strip** paired with interactive **SVG Historical Trend Charts** (switchable between **Temp**, **Rain**, and **Wind** across **7D**, **14D**, and **30D** windows) over the minimal **Dark** map theme.

<p align="center">
  <img src="./docs/screenshots/02-hourly-and-trends.png" alt="AeroTrack Hourly Forecast and 30-Day Historical Trends Chart on Dark Map" width="96%" />
</p>

### 3. 10-Day Extended Forecast, Favorites & Streets Map
Calibrated **10-day temperature range bars** with precipitation & wind badges, live-prefetched **Favorite Locations** (`London`, `New York`, `Sydney`), and the crisp **OpenStreetMap Streets** layer.

<p align="center">
  <img src="./docs/screenshots/03-forecast-and-favorites.png" alt="AeroTrack 10-Day Extended Forecast and Favorite Locations on Streets Map" width="96%" />
</p>

---

## ✨ Features

### 🗺️ Interactive Global Map (`WeatherMap.tsx`)
- **3 Switchable Map Styles:** Seamlessly toggle between **Satellite** (*Esri World Imagery + Boundaries & Places*), **Streets** (*OpenStreetMap*), and **Dark** (*Esri World Dark Gray Canvas*).
- **Click-Anywhere Weather Lookup:** Click any point on Earth to reverse-geocode its location and load live weather conditions immediately.
- **Live Markers & Coordinates:** Features a pulsing marker for the active city, pins for saved favorite locations, smooth `flyTo` transitions, and a live cursor latitude/longitude readout.

### 🌦️ Real-Time Conditions & Atmospheric Metrics (`CurrentWeather.tsx` & `MetricCard.tsx`)
- **Live Summary Card:** Displays current temperature, "feels like" temperature, WMO condition icon & label, timezone-accurate ticking local clock, formatted date, and daily high/low extremes.
- **6 Atmospheric Metric Cards:**
  - **UV Index** — Color-coded safety scale (*Low*, *Moderate*, *High*, *Very High*) with progress bar.
  - **Wind** — Speed (`km/h`), direction in degrees, and a rotating compass arrow.
  - **Humidity** — Relative moisture percentage with visual gauge.
  - **Precipitation** — Today's precipitation total (`mm`) with bar indicator.
  - **Pressure** — Mean sea-level pressure (`hPa`) with weather stability classification.
  - **Visibility** — Sight distance (`km`) with clarity indicator.
- **Instant Unit Switching:** Toggle between Celsius (`°C`) and Fahrenheit (`°F`) across the entire dashboard with preference persisted in `localStorage`.

### 📈 Forecasts & Historical Analytics
- **Hourly Forecast (`HourlyForecast.tsx`):** Scrollable 24-hour timeline highlighting the current hour, temperature, condition icon, and precipitation probability (`%`).
- **Interactive Historical Trends (`HistoricalTrends.tsx`):** Custom lightweight **SVG area & line charts** with hover tooltips comparing **past 7, 14, or 30 days** across:
  - **Temperature** (dual High / Low curves with area gradients)
  - **Rainfall** (`mm` daily totals)
  - **Wind** (`km/h` daily max wind speed)
- **10-Day Extended Forecast (`DailyForecast.tsx`):** Daily outlook featuring precipitation/wind badges and globally calibrated thermal range bars so warm and cold swings are immediately legible.

### 🎨 Glassmorphic UI, Search & Performance
- **Dynamic Weather Backgrounds (`DynamicBackground.tsx`):** Animated WMO-mapped atmospheric layers including rain droplets, drifting clouds, snowfall, twinkling night stars, fog mist, sun glow, and thunderstorm lightning flashes.
- **Debounced City Search & Geolocation (`SearchBar.tsx`):** Fast city/country autocomplete via Open-Meteo Geocoding plus one-click browser GPS auto-detection.
- **Favorites Management (`FavoritesList.tsx`):** Save/remove favorite cities (pre-seeded with *London*, *New York*, and *Sydney*) with live weather prefetched for every card and persisted in `localStorage`.
- **Resizable Sliding Panel:** Drag the sidebar handle between `300px` and `800px`, or collapse it completely to explore the full-screen map.
- **Smart 15-Minute Caching:** Uses `sessionStorage` caching per coordinate pair to keep navigation snappy and minimize redundant network requests.

---

## 🛠️ Tech Stack

### Web Application (`AeroTrack`)
| Layer | Technology |
| :--- | :--- |
| **Framework** | React 19 + TypeScript 6 |
| **Build Tool** | Vite 8 (with manual chunk splitting for `leaflet` & `three`) |
| **Maps & Tiles** | Leaflet 1.9 + Esri ArcGIS & OpenStreetMap tile layers |
| **Icons** | Lucide React |
| **Data Visualization** | Custom interactive SVG charts & CSS range gauges |
| **Styling** | Vanilla CSS glassmorphism, CSS variables, keyframe particle animations |
| **Persistence** | `localStorage` (settings & favorites) + `sessionStorage` (15-min API cache) |
| **Hosting** | Vercel |

### Companion Desktop App (`SkyGlow`)
| Layer | Technology |
| :--- | :--- |
| **GUI Framework** | Python 3 + PyQt6 (`>=6.4.0`) |
| **HTTP Client** | `requests` (`>=2.28.0`) |
| **Styling** | Custom QSS glassmorphic stylesheet (`src/styles.qss`) |
| **Architecture** | `QStackedLayout` background/content separation + `QThread` async workers |

---

## 🌍 APIs & Data Sources

AeroTrack requires **no API keys** out of the box and relies entirely on open, reliable services:

| Purpose | Provider |
| :--- | :--- |
| **Current, Hourly, 14-Day Forecast & 30-Day History** | [Open-Meteo Forecast API](https://open-meteo.com/) |
| **City Autocomplete Geocoding** | [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api) |
| **Reverse Geocoding (Primary)** | [BigDataCloud Client Reverse Geocoding API](https://www.bigdatacloud.com/) |
| **Reverse Geocoding (Fallback)** | [OpenStreetMap Nominatim](https://nominatim.openstreetmap.org/) |
| **Map Tiles (Satellite & Dark)** | Esri ArcGIS `World_Imagery`, `World_Boundaries_and_Places`, `World_Dark_Gray` |
| **Map Tiles (Streets)** | [OpenStreetMap](https://www.openstreetmap.org/) |

---

## 📁 Project Structure

```text
live-weather-tracker/
├── docs/
│   ├── banner.svg                        # Vector README hero banner
│   └── screenshots/                      # Live production screenshots
│       ├── 01-hero-dashboard.png
│       ├── 02-hourly-and-trends.png
│       └── 03-forecast-and-favorites.png
├── public/
│   ├── favicon.svg
│   ├── icons.svg
│   └── textures/                         # High-res Earth textures
├── src/
│   ├── components/
│   │   ├── CurrentWeather.tsx            # Hero temperature, local clock, unit & favorite toggles
│   │   ├── DailyForecast.tsx             # 10-day outlook with calibrated temperature bars
│   │   ├── DynamicBackground.tsx         # Weather-reactive animated particles & gradients
│   │   ├── FavoritesList.tsx             # Saved cities with live prefetched weather
│   │   ├── HistoricalTrends.tsx          # Interactive 7D/14D/30D SVG trend charts
│   │   ├── HourlyForecast.tsx            # 24-hour horizontal forecast cards
│   │   ├── MetricCard.tsx                # Reusable metric card with progress bar
│   │   ├── SearchBar.tsx                 # Debounced geocoding search + GPS detection
│   │   └── WeatherMap.tsx                # Leaflet map (Satellite, Streets, Dark)
│   ├── hooks/
│   │   └── useLocalStorage.ts            # Persistent state hook
│   ├── services/
│   │   ├── locationService.ts            # Geocoding, reverse geocoding & geolocation
│   │   ├── weatherService.ts             # Open-Meteo client, WMO mapping & caching
│   │   ├── location_service.py           # Python location service (desktop)
│   │   └── weather_service.py            # Python weather service (desktop)
│   ├── ui/                               # PyQt6 desktop UI modules (SkyGlow)
│   │   ├── background.py
│   │   ├── current_weather.py
│   │   ├── daily_forecast.py
│   │   ├── favorites_list.py
│   │   ├── historical_chart.py
│   │   ├── hourly_forecast.py
│   │   ├── main_window.py
│   │   ├── map_search.py
│   │   ├── metrics_grid.py
│   │   └── search_bar.py
│   ├── utils/
│   │   └── config.py                     # Desktop JSON settings loader/saver
│   ├── App.tsx                           # Main web application shell & resizable layout
│   ├── App.css
│   ├── index.css                         # Glassmorphic design system & animations
│   ├── main.tsx                          # React entrypoint
│   └── styles.qss                        # PyQt6 desktop stylesheet
├── index.html                            # SEO, Open Graph & Twitter metadata
├── package.json                          # Web dependencies & npm scripts
├── requirements.txt                      # Python desktop dependencies
├── run.py                                # PyQt6 desktop app launcher
├── settings.json                         # Default desktop config
├── tsconfig.json
└── vite.config.ts
```

---

## 🚀 Getting Started

### Option 1 — Run the Web App Locally

```bash
# 1. Clone the repository
git clone https://github.com/Deep-tech-1314/live-weather-tracker.git
cd live-weather-tracker

# 2. Install dependencies
npm install

# 3. Start the development server
npm run dev
```

Open the local URL printed by Vite (typically `http://localhost:5173`).

#### Available npm Scripts
| Command | Description |
| :--- | :--- |
| `npm run dev` | Start Vite development server with HMR |
| `npm run build` | Type-check (`tsc -b`) and build production bundle to `dist/` |
| `npm run lint` | Run ESLint across the repository |
| `npm run preview` | Preview the production build locally |

---

### Option 2 — Companion Desktop App (PyQt6)

This repository also includes **SkyGlow**, a native Python/PyQt6 desktop weather tracker sharing the same Open-Meteo data pipeline and glassmorphic aesthetic.

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Launch the desktop app
python run.py
```

---

## ☁️ Deployment

The web app is deployed on **Vercel**:

- **Live Production URL:** [https://live-weather-tracker.vercel.app/](https://live-weather-tracker.vercel.app/)
- **Framework Preset:** Vite
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Environment Variables:** None required

To connect this GitHub repository for automatic CI/CD previews on Vercel:
1. Open your Vercel project dashboard → **Settings → Git**.
2. Click **Connect GitHub** and select **`Deep-tech-1314/live-weather-tracker`**.
3. Every future push to `main` will automatically rebuild and redeploy to production.

---

## 👤 Author

**Deep-tech-1314** — [GitHub Profile](https://github.com/Deep-tech-1314) · [Live App](https://live-weather-tracker.vercel.app/)

---

<div align="center">

⭐ **If you found AeroTrack useful, consider starring the repository!**

**[Launch Live Weather Tracker →](https://live-weather-tracker.vercel.app/)**

</div>
