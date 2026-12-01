"""Usage examples for multi-year CRN MSP 500 analysis and filtered exports."""

from __future__ import annotations

import pandas as pd
import requests

from crn_msp_scraper import DATA_URL, DEFAULT_HEADERS


def get_available_years() -> list[str]:
    """Return all numeric years exposed by the CRN MSP JSON feed."""
    response = requests.get(DATA_URL, headers=DEFAULT_HEADERS, timeout=30)
    response.raise_for_status()
    data = response.json()
    return sorted(k for k in data.keys() if k.isdigit())


def get_msp_data_by_year(year: str) -> list[dict] | None:
    """Fetch raw company list for a single year."""
    response = requests.get(DATA_URL, headers=DEFAULT_HEADERS, timeout=30)
    response.raise_for_status()
    data = response.json()

    if year not in data:
        print(f"Year {year} is not available.")
        return None
    return data[year]["data"]


def compare_years(year1: str, year2: str) -> None:
    """Compare company additions and removals between two directory years."""
    data1 = get_msp_data_by_year(year1)
    data2 = get_msp_data_by_year(year2)
    if not data1 or not data2:
        return

    companies1 = {c["Company"] for c in data1 if c.get("Company")}
    companies2 = {c["Company"] for c in data2 if c.get("Company")}

    added = sorted(companies2 - companies1)
    removed = sorted(companies1 - companies2)

    print(f"\nComparison {year1} vs {year2}:")
    print(f"  {year1} count:   {len(companies1)}")
    print(f"  {year2} count:   {len(companies2)}")
    print(f"  New entrants:  {len(added)}")
    print(f"  Removed:       {len(removed)}")

    if added:
        print("\n  Sample new entrants (first 10):")
        for idx, company in enumerate(added[:10], 1):
            print(f"    {idx}. {company}")


def export_specific_category(year: str, category: str) -> None:
    """Export a single MSP category (e.g., Elite150) to an Excel file."""
    companies = get_msp_data_by_year(year)
    if not companies:
        return

    filtered = [c for c in companies if c.get("Category") == category]
    df = pd.DataFrame(
        [
            {
                "Company Name": c.get("Company", ""),
                "Website URL": c.get("URL", ""),
                "LinkedIn": c.get("Linkedin_Link", ""),
                "Location": c.get("Location", ""),
            }
            for c in filtered
        ]
    )

    filename = f"MSP_{year}_{category}.xlsx"
    df.to_excel(filename, index=False)
    print(f"\nExported {len(df)} '{category}' companies to {filename}")


if __name__ == "__main__":
    print("=" * 60)
    print("CRN MSP Multi-Year Analysis Examples")
    print("=" * 60)

    years = get_available_years()
    print(f"\n1. Available years: {', '.join(years)}")

    if len(years) >= 2:
        print("\n2. Year-over-year diff:")
        compare_years(years[-2], years[-1])

    print("\n3. Filtered category export:")
    export_specific_category("2026", "Elite150")
