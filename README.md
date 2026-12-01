# CRN MSP 500 API Extractor

An **API-first Python data extraction pipeline** for the CRN MSP 500 directory (`2014–2026`). Instead of relying on slow, fragile headless browsers (Selenium/Playwright), this scraper queries the underlying Adobe Experience Manager (AEM) JSON endpoint directly and exports clean, analysis-ready `CSV` and `XLSX` tables.

## Key Engineering Highlights

- **Direct JSON Endpoint Discovery**: Reverse-engineered the AEM frontend (`filter.js` -> `shared.js` -> `/data-source/msp/msp-data.json`) to eliminate browser automation overhead.
- **High Field Coverage**: Verified on the 2026 directory (**500 companies**):
  - **Website URL coverage**: `500 / 500` (`100%`)
  - **LinkedIn Company Page coverage**: `470 / 500` (`94%`)
  - **Segments**: Elite 150 (`150`), Pioneer 250 (`250`), Security MSP 100 (`100`)
- **Multi-Year Support**: Extracts any available year (`2014–2026`) and supports year-over-year company diffing and category filtering (`usage_examples.py`).
- **Clean Deliverables**: Exports UTF-8 BOM CSV (Excel-safe) and formatted `.xlsx` spreadsheets with coverage diagnostics.

## Sample Output

See [`sample_output.csv`](./sample_output.csv) for a 10-row preview (full commercial datasets are excluded from this repository).

| Company Name | Website URL | LinkedIn Company Page | Category | Location |
| :--- | :--- | :--- | :--- | :--- |
| 5 Point Technology, LLC | `https://5pointtechnology.com` | `.../company/5-point-technology/` | Elite150 | Rockland, Massachusetts |
| Abacus Group | `https://abacusgroupllc.com` | `.../company/abacus-group/` | Elite150 | New York, New York |
| Acuative | `https://acuative.com` | `.../company/acuative` | Elite150 | Fairfield, New Jersey |

## Quick Start

```bash
pip install -r requirements.txt

# Extract default year (2026) into timestamped CSV and XLSX files
python crn_msp_scraper.py

# Extract a specific year
python crn_msp_scraper.py --year 2025

# Run multi-year comparison and category export examples
python usage_examples.py
```

## Project Layout

```text
crn-msp-api-extractor/
├── crn_msp_scraper.py   # Main CLI scraper (JSON API -> CSV/XLSX + coverage stats)
├── usage_examples.py    # Multi-year listing, YoY diffing, and category export helpers
├── sample_output.csv    # 10-row schema sample
├── requirements.txt     # Python dependencies
└── LICENSE              # MIT License
```

## Stack

`Python 3.10+` · `requests` · `pandas` · `openpyxl`

## Notice

Intended for public directory analysis and engineering demonstration. Please respect the target website's Terms of Service and avoid excessive request rates.
