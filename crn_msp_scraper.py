"""CRN MSP 500 API-first scraper.

Fetches structured company directory data directly from the underlying AEM
JSON endpoint (no Selenium/browser overhead) and exports clean CSV and XLSX
files with field-coverage statistics.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from typing import Any

import pandas as pd
import requests

DATA_URL = "https://www.crn.com/data-source/msp/msp-data.json"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def fetch_msp_data(year: str = "2026", timeout: int = 30) -> list[dict[str, Any]] | None:
    """Fetch company records for a given year from the CRN MSP JSON feed."""
    print(f"Fetching CRN MSP data for year {year}...")

    try:
        response = requests.get(DATA_URL, headers=DEFAULT_HEADERS, timeout=timeout)
        response.raise_for_status()
        data = response.json()

        if year not in data:
            available_years = sorted(k for k in data.keys() if k.isdigit())
            raise ValueError(
                f"Year '{year}' is unavailable. Available years: {', '.join(available_years)}"
            )

        companies = data[year]["data"]
        print(f"Fetched {len(companies)} company records.")
        return companies

    except requests.exceptions.RequestException as exc:
        print(f"Network error while fetching data: {exc}")
        return None
    except json.JSONDecodeError as exc:
        print(f"Failed to parse JSON response: {exc}")
        return None
    except Exception as exc:
        print(f"Unexpected error: {exc}")
        return None


def extract_company_info(companies: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Normalize raw JSON objects into a flat tabular schema."""
    return [
        {
            "Company Name": company.get("Company", ""),
            "Website URL": company.get("URL", ""),
            "LinkedIn Company Page": company.get("Linkedin_Link", ""),
            "Category": company.get("Category", ""),
            "Location": company.get("Location", ""),
            "Business Model": company.get("Business_Model", ""),
            "CEO": company.get("CEO_Name_Title", ""),
            "Description": company.get("Description", ""),
        }
        for company in companies
    ]


def save_to_files(
    data: list[dict[str, str]], base_filename: str = "CRN_MSP_500"
) -> pd.DataFrame:
    """Export normalized records to timestamped Excel (.xlsx) and CSV files."""
    df = pd.DataFrame(data)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    excel_filename = f"{base_filename}_{timestamp}.xlsx"
    df.to_excel(excel_filename, index=False, sheet_name="MSP 500")
    print(f"Saved Excel: {excel_filename}")

    csv_filename = f"{base_filename}_{timestamp}.csv"
    df.to_csv(csv_filename, index=False, encoding="utf-8-sig")
    print(f"Saved CSV:   {csv_filename}")

    return df


def print_statistics(df: pd.DataFrame) -> None:
    """Print category breakdown, link coverage metrics, and a 10-row preview."""
    total = len(df)
    print("\n" + "=" * 60)
    print("Dataset Summary")
    print("=" * 60)
    print(f"Total companies: {total}")

    print("\nBreakdown by category:")
    print(df["Category"].value_counts().to_string())

    linkedin_count = int(
        ((df["LinkedIn Company Page"] != "") & df["LinkedIn Company Page"].notna()).sum()
    )
    website_count = int(
        ((df["Website URL"] != "") & df["Website URL"].notna()).sum()
    )

    if total > 0:
        print(f"\nWebsite URL coverage:  {website_count}/{total} ({website_count / total * 100:.1f}%)")
        print(f"LinkedIn URL coverage: {linkedin_count}/{total} ({linkedin_count / total * 100:.1f}%)")

    print("\n" + "=" * 60)
    print("Preview (first 10 rows)")
    print("=" * 60)
    preview_cols = ["Company Name", "Website URL", "LinkedIn Company Page", "Category"]
    print(df[preview_cols].head(10).to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="CRN MSP 500 JSON API Extractor")
    parser.add_argument("--year", default="2026", help="Target directory year (default: 2026)")
    parser.add_argument(
        "--output-prefix",
        default="CRN_MSP_500",
        help="Base filename prefix for CSV/XLSX outputs",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("CRN MSP 500 API Extractor")
    print("=" * 60)

    companies = fetch_msp_data(year=args.year)
    if not companies:
        print("Extraction failed; exiting.")
        return

    extracted = extract_company_info(companies)
    df = save_to_files(extracted, base_filename=args.output_prefix)
    print_statistics(df)


if __name__ == "__main__":
    main()
