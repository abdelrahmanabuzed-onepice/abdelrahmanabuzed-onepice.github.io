# Abdelrahman Abouzed — Portfolio Hub & Interactive Demos (`abdelrahmanabuzed-onepice.github.io`)

[![Portfolio Hub](https://img.shields.io/badge/Live_Site-abdelrahmanabuzed--onepice.github.io-0ea5e9)](https://abdelrahmanabuzed-onepice.github.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Canonical GitHub Pages portfolio hub, structured JSON-LD `@graph` directory, and live client-side interactive demos for **Abdelrahman Abouzed (`عبدالرحمن أبوزيد`)**.

## Pages & Interactive Demos

- **Main Portfolio Hub (`/`)**: Features **18 active maintained repositories** (**1,272** verified automated tests across Python 3.9–3.12, Go, TypeScript/Vitest, and .NET 8), **8** real desktop/HUD screenshots in `assets/screenshots/`, transparent accounting of **10 archived/consolidated legacy suites**, Payhip toolkits, and `SoftwareSourceCode` / `FAQPage` JSON-LD strictly mirrored with visible page text.
- **Raseed (`رصيد`) Inventory & Reorder Demo (`/demos/stockroom/`)**: Interactive Arabic RTL B2B computer store sales, profit margin, coverage-horizon reorder planner, and UTF-8 BOM CSV export.
- **Arabic Mobile Storefronts Showcase (`/work/`)**: Mobile-first restaurant and confectionery ordering showcase (`زاد الخير` and `نيمورا`) with compressed WebP mobile captures and self-hosted Cairo WOFF2 typography.
- **Open Arabic Engineering Book (`/books/AlBenaa_AlHandasi_Languages_And_Databases_Book_AR.pdf`)**: 47-page illustrated RTL Arabic engineering guide (*البناء الهندسي*) with 13 chapters and 18 vector SVG diagrams covering `C`, `Modern C++20`, `.NET 8 & C# MVVM`, `SQL & SQLite WAL`, `Go`, `Python 3.12 FastAPI`, and defensive application security.
- **Crawl & Context Artifacts**: `sitemap.xml`, `robots.txt`, `llms.txt`, and `og-cover.png` (`1200x630`).

## Local Verification

Run the automated SEO, HTML semantics, JSON-LD mirroring, and asset integrity check:

```bash
python scripts/verify_site.py
```

Automated CI runs via `.github/workflows/verify-site.yml`.
