# Changelog — `abdelrahmanabuzed-onepice.github.io`

## [2026-12-28] — Anime Tray Companion (`Kuro` v1.0.0) Publication & 15-System Sync

### Added & Updated
- **15 Active Systems & `1,149` Verified Tests**: Added `anime-tray-companion` (`v1.0.0`, `16` Pytest across Python 3.9–3.12) across JSON-LD `SoftwareSourceCode` + `ItemList`, visible repository cards, `llms.txt`, `README.md`, and `scripts/verify_site.py`.

## [2026-12-27] — BugHunter AI v2.2.0, Daily Automations v1.0.2 & AI Roundtable CF Sync

### Updated
- **14 Active Systems & `1,133` Verified Tests**: Added `ai-roundtable-cf` (`80` Vitest + `13` Pytest) to JSON-LD `SoftwareSourceCode` + `ItemList`, visible cards, `llms.txt`, and `scripts/verify_site.py`; upgraded `bughunter-ai` to `v2.2.0` (`133` Pytest) and `daily-automations` to `v1.0.2` (`226` Pytest).

## [2026-12-20] — SEO, Visual Proof & Portfolio Alignment Remediation

### Fixed & Added
- **Open Arabic Engineering Book Publication**: Hosted the 47-page illustrated RTL Arabic engineering PDF `books/AlBenaa_AlHandasi_Languages_And_Databases_Book_AR.pdf` (*البناء الهندسي: دليل لغات البرمجة وقواعد البيانات* — 13 chapters, 18 vector SVGs) alongside `assets/screenshots/albenaa-book-banner.png`, indexed in `index.html`, `sitemap.xml`, and `llms.txt`.
- **Social Card & `hreflang` Repair (`P1-3`)**: Generated crisp `og-cover.png` (`1200x630`) via headless Chromium and updated `og:image` / `twitter:image` across `/`, `/work/`, and `/demos/stockroom/`; removed invalid `#arabic-overview` fragment `hreflang`.
- **Visual Screenshots & Flagship Spotlight (`P3-1`)**: Added 8 verified same-origin screenshots under `assets/screenshots/` (`pcman-dashboard.png`, `netsentinel-hud.png`, `localai-hud.png`, `bughunter-report.png`, `rproxy-hud.png`, `logpulse-report.png`, `qa-tracker.png`, `daily-hub.png`) with descriptive `alt` text and dimensions.
- **Interactive Demos Integration & Author Unification (`P2-1`, `P2-2`)**: Linked `/work/` and `/demos/stockroom/` from root `index.html`, `llms.txt`, and `sitemap.xml` (`lastmod=2026-12-20`); added canonical URLs, unique metadata, monotonic heading structure (`h1 -> h2 -> h3`), back-navigation, and JSON-LD on `/work/` and `/demos/stockroom/`; unified author identity as `عبدالرحمن أبوزيد` / `Abdelrahman Abouzed`.
- **Scope, Count & Pricing Consistency (`P1-2`)**: Aligned all 13 active systems (`1,019` verified tests) and 10 archived legacy suites; removed inaccurate `ELF/APK`, `YARA`, `fastapi` (on `local-ai-prompt-toolkit`), `avalonia`/`linux` (on `PCMan`), `wpf-ui`/`windows` (on `PCMan.Linux`), and `PCMan-v3` claims; unified `everyday-dev-tools` to `10` scripts and FastAPI QA service pricing to `$35+`.
- **Packaging & Automated Verification (`P1-1`, `P2-3`)**: Added 21-line MIT `LICENSE`, `README.md`, `CHANGELOG.md`, `scripts/verify_site.py`, and `.github/workflows/verify-site.yml`.
