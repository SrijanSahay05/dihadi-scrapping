import argparse
import asyncio
import sys

from scrapers.justdial import JustDialScraper
from utils.excel import append_to_sheet
from utils.phone import dedup

OUTPUT_FILE = "output/justdial_leads.xlsx"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scrape JustDial business listings and save to Excel."
    )
    parser.add_argument("-l", "--location", help="City / location (e.g. Faridabad)")
    parser.add_argument(
        "-c", "--category", help="Business category (e.g. Demolition Contractors)"
    )
    return parser.parse_args()


def prompt_if_missing(args: argparse.Namespace) -> tuple[str, str]:
    location = args.location
    category = args.category
    if not location:
        location = input("Enter location (e.g. Faridabad): ").strip()
    if not category:
        category = input("Enter category (e.g. Demolition Contractors): ").strip()
    if not location or not category:
        print("Error: both location and category are required.")
        sys.exit(1)
    return location, category


async def main() -> None:
    args = parse_args()
    location, category = prompt_if_missing(args)

    print(f"\nScraping JustDial: '{category}' in '{location}'")
    print("A Chrome window will open — don't close it while scraping.\n")

    scraper = JustDialScraper()
    records = await scraper.run(location=location, category=category)

    if not records:
        print("\nNo records found. JustDial may have changed its layout.")
        sys.exit(0)

    records = dedup(records)
    written = append_to_sheet(
        OUTPUT_FILE, category=category, location=location, rows=records
    )
    print(f"\nDone. {written} records appended to {OUTPUT_FILE}")
    print(f"Sheet: {category}_{location}")


if __name__ == "__main__":
    asyncio.run(main())
