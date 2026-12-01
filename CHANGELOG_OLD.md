# Older changelog entries

### 1.0.5 (2026-06-23)

- (backfisch88) Maintenance release: cleaned up devDependencies, fixed io-package.json schema issues, updated admin/release-script dependency requirements, replaced plain setTimeout with adapter-managed timers, removed obsolete backup files

### 1.0.0 (2026-05-22)

- (backfisch88) Complete redesign of the web UI (glassmorphism, fully responsive for iPhone, iPad and desktop)
- (backfisch88) Improved ADS-B fallback system (adsb.lol → adsb.fi)
- (backfisch88) New flight statistics with heatmap, heavy aircraft and special livery tracking
- (backfisch88) Cleaner TypeScript codebase

### 0.5.0 (2026-04-01)

- (backfisch88) Added configurable visualization settings, visual source selection, aircraft prioritization
- (backfisch88) Added squawk/emergency detection
- (backfisch88) Improved admin map behavior and mobile layout fixes

### 0.2.0 (2026-03-01)

- (backfisch88) Added HexDB route/image support, German airport city names
- (backfisch88) Improved speech trigger handling, overflight-only mode

### 0.1.0 (2026-02-01)

- (backfisch88) Initial release
## 1.3.3 (2026-08-11)

- (backfisch88) Fixed a flicker regression on the Statistics page (Yesterday/Top Airlines/Top Routes panels) caused by two competing DOM-update mechanisms; unified into a single, race-free update path. Reduced daily history to 5 entries and expanded alltime airline/route rankings to top 10 with column-fill layout. Fixed intermittent mouse-wheel scrolling on the Heatmap hour scroller (scroll-snap was fighting small wheel deltas).

## 1.3.2 (2026-08-09)

- (backfisch88) Translated the remaining hardcoded English hour-card badges (NOW/PEAK/HR) on the Heatmap page to follow the `webLanguage` setting.

## 1.3.1 (2026-08-09)

- (backfisch88) Fixed flicker on all web UI pages caused by redundant DOM writes on every poll cycle (most noticeable on the Live Frame page). Added mouse wheel and click-and-drag support for the heatmap hour scroller (previously touch-only). Fixed runway/window-position display logic that only recognized German words, breaking display in English mode.

## 1.3.0 (2026-08-08)

- (backfisch88) Full bilingual support (English/German) for both the web UI and all dynamic flight/statistics text written to states, following a new `webLanguage` setting (auto/en/de). Adapter log messages remain English-only regardless of this setting, as required.
- (backfisch88) Fixed 404s for cached aircraft/airline images after the Simple-API removal; images are now served directly by the built-in web server.
- (backfisch88) Fixed relative HTTP redirects causing "Invalid URL" errors in external API requests.
- (backfisch88) HTTP 400/404 responses from external flight-data APIs (expected for aircraft with no available data) are now logged at debug level instead of warn.
- (backfisch88) Fixed a visual flicker on the Live Frame page caused by redundant DOM updates every 5 seconds.
- (backfisch88) Various smaller layout and translation fixes across the web UI.

## 1.2.0 (2026-08-07)

- (backfisch88) JetFrame now runs its own built-in web server for the user-facing pages (index.html, frame.html, heatmap.html, stats.html) - no external Simple-API adapter is required anymore. New `webPort` setting (default 8189). Simple-API config is now optional and only used for classic ioBroker VIS widget integration.

## 1.1.0 (2026-08-07)

- (backfisch88) Full English localization (logs, state values, web UI), button role fix (read=false), interval validation, image cache size limit, restored admin settings page, orphaned static file cleanup

## 1.0.7 (2026-06-23)

- (backfisch88) Bugfix release: build output is now committed to the repository (required by the ioBroker repo-checker), added CHANGELOG_OLD.md for older changelog entries

## 1.0.6 (2026-06-23)

- (backfisch88) Bugfix release: removed invalid io-package.json schema property, translated README.md to English, removed the last plain setTimeout()-based fallback in favor of mandatory adapter-managed delay()
