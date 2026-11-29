![Logo](admin/jetframe.png)

# ioBroker.jetframe

[![NPM version](https://img.shields.io/npm/v/iobroker.jetframe.svg)](https://www.npmjs.com/package/iobroker.jetframe)
[![Downloads](https://img.shields.io/npm/dm/iobroker.jetframe.svg)](https://www.npmjs.com/package/iobroker.jetframe)
[![NPM](https://nodei.co/npm/iobroker.jetframe.png?downloads=true)](https://www.npmjs.com/package/iobroker.jetframe)

## JetFrame

**JetFrame** is an ioBroker adapter for live flight tracking and visualization based on ADS-B data. It detects aircraft flying past your window and displays them in a modern web app with a rendered aircraft, flight information and statistics.

## Features

- **Live flight tracking** via ADS-B (adsb.lol with automatic fallback to adsb.fi)
- **Window detection** – only shows aircraft that actually pass through your field of view
- **Real-time visualization** with a rendered aircraft (sky, airline tail, lighting), flight route and live values
- **Heatmap** – daily statistics with spotter-time analysis and best spotting time
- **Statistics** – record days, heavy-aircraft tracking, special-livery detection
- **Speech output** – optional, via browser TTS or external ioBroker objects
- **Runway detection** – shows the probable departure/arrival runway
- **Responsive web UI** – optimized for iPhone, iPad and desktop (portrait and landscape)
- **Overflight mode** – optional detection of aircraft passing directly overhead
- **Emergency detection** – squawk 7500/7600/7700 are highlighted

## Requirements

- ioBroker js-controller ≥ 6.0.11
- Node.js ≥ 22
- Simple-API adapter (for the web interface)
- ADS-B coverage near you (public APIs are used, no own receiver required)

## Configuration

After installation, configure the adapter under **Admin → JetFrame → Instance → Settings**:

| Setting | Description |
|---|---|
| **Home coordinates** | Latitude and longitude of your location |
| **Airport** | IATA code, name and coordinates of the nearest airport |
| **Search radius (nm)** | Radius (nautical miles) around the airport used for ADS-B queries |
| **Window direction** | Compass bearing your window faces (0° = north) |
| **Window field of view** | Field of view of your window, in degrees (e.g. 90°) |
| **Altitude limits** | Minimum/maximum altitude (ft) at which aircraft are shown |
| **Poll interval** | How often new aircraft are searched for (search and live tracking) |
| **Overflights** | Enables detection of aircraft passing directly overhead |
| **Speech output** | Browser TTS, external ioBroker object, or disabled |
| **Images** | Configuration for external airline and manufacturer logos |

## Web Interface

JetFrame runs its own built-in web server - no Simple-API or other adapter is required. The web app is reachable directly at:

```
http://<iobroker-ip>:<webPort>/index.html
```

The port (`webPort`, default `8189`) is configurable in the adapter settings.

### Pages

| Page | URL | Description |
|---|---|---|
| **Home** | `index.html` | Overview, system status, navigation |
| **Live Frame** | `frame.html` | Real-time aircraft display |
| **Heatmap** | `heatmap.html` | Daily statistics and best spotting time |
| **Statistics** | `stats.html` | Records, all-time rankings, daily history |

### URL Parameters

| Parameter | Example | Description |
|---|---|---|
| `instance` | `?instance=1` | Adapter instance (default: `0`) |
| `source` | `?source=overflight` | Display mode: `current`, `airport`, `overflight` |

### Language

The web UI pages (`index.html`, `frame.html`, `heatmap.html`, `stats.html`) are in English. The admin configuration page is fully translated into all 11 supported ioBroker languages. The optional spoken voice announcements (`speechText`, configurable via `speechTemplate`) remain German by default, since this is a user-configurable, German-targeted voice feature; the template can be freely edited to any language.

## ioBroker States

The adapter creates the following states under `jetframe.0.*`:

### Status

| State | Type | Description |
|---|---|---|
| `enabled` | boolean | Enable/disable the adapter |
| `status` | string | Current status text |
| `clearImageCache` | boolean | Trigger: clear the image cache |

### Current flight (`current.*`)

| State | Description |
|---|---|
| `callsign` | IATA callsign (e.g. `LH123`) |
| `routeDisplayText` | Route as text (e.g. `Frankfurt → Munich`) |
| `routeCodesText` | Route as IATA codes (e.g. `FRA → MUC`) |
| `airlineName` | Airline name |
| `aircraftTypeText` | Aircraft type (e.g. `Airbus A321`) |
| `aircraftSize` | Size class (`Narrowbody`, `Widebody`, `Jumbo`, …) |
| `registration` | Registration (e.g. `D-AIBL`) |
| `altitudeFt` | Altitude in feet |
| `speedKt` | Speed in knots |
| `verticalRate` | Climb/descent rate (ft/min) |
| `probableRunwayText` | Probable runway (e.g. `RWY 25L`) |
| `windowPositionText` | Window position (e.g. `left of window · 12°`) |
| `modeVisText` | Mode text (e.g. `🛬 Landing Frankfurt`) |
| `speechText` | Speech-output text |
| `specialLiveryVisText` | Special livery (e.g. `100th Anniversary`) |
| `emergencyText` | Emergency info (for squawk 7500/7600/7700) |

### Statistics (`statistics.today.*`, `statistics.yesterday.*`, `statistics.alltime.*`)

Daily statistics with flight count, landings, departures, overflights, best spotting time, heavy-aircraft counter, special-livery counter, top airlines and top routes.

## Aircraft display

The live page draws the aircraft from neutral aircraft models shipped with the adapter. JetFrame does not download aircraft photos or airline/manufacturer logos.

The aircraft models, the liveries (paint schemes, lettering, tail artwork I drew myself) and the masks that go with them are AI-generated. They are artistic approximations and not official or true-to-scale depictions of the real aircraft, airlines or their liveries. The airline tail drawings from abbyfour (see below) are the exception.

The airline tail drawings come from [abbyfour/airline-tails](https://github.com/abbyfour/airline-tails) (Apache License 2.0). I ship them with the adapter, adjusted to the fin frame and mirrored for the port side; the licence text and the list of changes are in `admin/aircraft/tails` (`LICENSEabbyfour`, `NOTICE.md`). Airlines that are not covered there use simplified fins I drew myself.

## Privacy & Legal Notice

JetFrame queries public ADS-B APIs:

- **[adsb.lol](https://adsb.lol)** – primary data source
- **[adsb.fi](https://adsb.fi)** – automatic fallback
- **[HexDB.io](https://hexdb.io)** – route and airline information
- **[adsbdb](https://www.adsbdb.com)** – route fallback
- **[adsb.lol route API](https://api.adsb.lol/docs)** (ODbL) – last route fallback, checked against the aircraft position

All data is stored exclusively locally within ioBroker. No user data is shared with third parties.

ADS-B data consists of publicly broadcast signals transmitted by aircraft. Its use is legal in most countries and is tolerated by aviation authorities. Responsibility for lawful use lies with the operator.

All trademarks, logos, airline names, aircraft images and related content remain the property of their respective rights holders. JetFrame is not affiliated with, endorsed by, or officially connected to any airline, airport, aircraft manufacturer, JetPhotos, ADS-B provider, or flight-tracking service.

This adapter is intended exclusively for private, informational, non-commercial local visualization. Users are responsible for complying with the licenses and API terms of the configured external services.

## Changelog

<!--
    Placeholder for the next version (at the beginning of the line):
    ### **WORK IN PROGRESS**
-->
### **WORK IN PROGRESS**

- (backfisch88) Fixed: wing vapour on landing starts at the wing's trailing edge. Gallery: previews and the detail view show the real sky; livery thumbnails render in parallel, nearest card first, with cached type data.
- (backfisch88) New: complete redesign. All pages (live display, statistics, heatmap, gallery) share one sky background that follows the sun and the real weather at home.
- (backfisch88) New: the live display no longer shows photos. The aircraft is drawn as a side-view model (120 types: airliners, regional jets, turboprops, business jets, light aircraft, helicopters) and painted live in the airline's livery with lettering and tail fin, starboard and port side.
- (backfisch88) New: liveries for about 545 airlines, special liveries and helicopter operators by registration; fleet lists decide which airline flies which type.
- (backfisch88) New: landing gear that follows the flight phase, position lights, beacons and strobes, turning propellers and rotors, wing vapour on approach.
- (backfisch88) New: gallery of all models, liveries and fins with search, filters, gear and mirror toggle and PDF export.
- (backfisch88) New: tail fins from abbyfour/airline-tails (Apache-2.0, licence shipped); logos are only loaded at run time from Soaring Symbols or logo.dev (own key, cached in the browser), Norwegian fin heroes from Wikimedia Commons; a source line is shown wherever they appear.
- (backfisch88) Removed: obsolete states `logoUrl`, `jetphotosUrl`, `jetphotosImageUrl`, `localLogoUrl`, `localImageUrl`, `finalImageUrl`, `manufacturerLogoText`, `manufacturerLogoUrl` and `clearImageCache` (deleted on start).
- (backfisch88) Removed: classic view and all photo and logo downloads; no more scraping of Flightradar24 and Flightera (routes come from standing data, HexDB, adsbdb and adsb.lol).
- (backfisch88) New: adsb.lol route API as last route fallback (checked against the aircraft position).
- (backfisch88) Fixed: frame page: colour below the info panel on iPhone.
- (backfisch88) Changed: frame page: info panel sits lower on iPhone, more room for the aircraft; press and hold the title for layout diagnostics.
- (backfisch88) New: frame page: the arrow at "left/right of the window" turns live to the aircraft; Safari bars take the panel colour.
- (backfisch88) Changed: ADS-B source order adsb.fi, adsb.lol (backup), airplanes.live; @iobroker/testing 6.3.4.
- (backfisch88) Docs: aircraft models and liveries are AI-generated approximations, not official depictions.

### 1.3.3 (2026-08-11)

- (backfisch88) Fixed a flicker regression on the Statistics page (Yesterday/Top Airlines/Top Routes panels) caused by two competing DOM-update mechanisms; unified into a single, race-free update path. Reduced daily history to 5 entries and expanded alltime airline/route rankings to top 10 with column-fill layout. Fixed intermittent mouse-wheel scrolling on the Heatmap hour scroller (scroll-snap was fighting small wheel deltas).

### 1.3.2 (2026-08-09)

- (backfisch88) Translated the remaining hardcoded English hour-card badges (NOW/PEAK/HR) on the Heatmap page to follow the `webLanguage` setting.

### 1.3.1 (2026-08-09)

- (backfisch88) Fixed flicker on all web UI pages caused by redundant DOM writes on every poll cycle (most noticeable on the Live Frame page). Added mouse wheel and click-and-drag support for the heatmap hour scroller (previously touch-only). Fixed runway/window-position display logic that only recognized German words, breaking display in English mode.

### 1.3.0 (2026-08-08)

- (backfisch88) Full bilingual support (English/German) for both the web UI and all dynamic flight/statistics text written to states, following a new `webLanguage` setting (auto/en/de). Adapter log messages remain English-only regardless of this setting, as required.
- (backfisch88) Fixed 404s for cached aircraft/airline images after the Simple-API removal; images are now served directly by the built-in web server.
- (backfisch88) Fixed relative HTTP redirects causing "Invalid URL" errors in external API requests.
- (backfisch88) HTTP 400/404 responses from external flight-data APIs (expected for aircraft with no available data) are now logged at debug level instead of warn.
- (backfisch88) Fixed a visual flicker on the Live Frame page caused by redundant DOM updates every 5 seconds.
- (backfisch88) Various smaller layout and translation fixes across the web UI.

### 1.2.0 (2026-08-07)

- (backfisch88) JetFrame now runs its own built-in web server for the user-facing pages (index.html, frame.html, heatmap.html, stats.html) - no external Simple-API adapter is required anymore. New `webPort` setting (default 8189). Simple-API config is now optional and only used for classic ioBroker VIS widget integration.

Older entries can be found in [CHANGELOG_OLD.md](CHANGELOG_OLD.md).

## License

MIT License

Copyright (c) 2026 backfisch88 <h@h.de>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
