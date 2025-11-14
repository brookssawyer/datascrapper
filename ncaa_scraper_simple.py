#!/usr/bin/env python3
"""
NCAA Stats Scraper - Simple Version
Uses requests library as a lightweight alternative
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
from typing import Dict, List


class SimpleNCAAStatsScraper:
    """Simple scraper using requests library"""

    def __init__(self):
        """Initialize the scraper"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })

    def scrape_team_page(self, url: str) -> Dict:
        """
        Scrape data from a team statistics page

        Args:
            url (str): URL of the team page

        Returns:
            dict: Scraped data including team info and statistics
        """
        print(f"Fetching: {url}")

        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            return {
                'url': url,
                'error': str(e),
                'tables': []
            }

        # Parse with BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract data
        data = {
            'url': url,
            'title': soup.title.string if soup.title else 'N/A',
            'tables': []
        }

        # Extract team name/header
        header = soup.find('h1')
        if header:
            data['team_name'] = header.get_text(strip=True)

        # Also try other common selectors for team name
        if 'team_name' not in data:
            breadcrumb = soup.find('nav', {'aria-label': 'breadcrumb'})
            if breadcrumb:
                items = breadcrumb.find_all('li')
                if items:
                    data['team_name'] = items[-1].get_text(strip=True)

        # Extract all tables
        tables = soup.find_all('table')
        print(f"Found {len(tables)} table(s) on the page")

        for idx, table in enumerate(tables):
            try:
                # Try to parse table with pandas
                df = pd.read_html(str(table))[0]
                data['tables'].append({
                    'table_index': idx,
                    'dataframe': df,
                    'shape': df.shape,
                    'columns': list(df.columns)
                })
                print(f"Table {idx}: {df.shape[0]} rows x {df.shape[1]} columns")
            except Exception as e:
                print(f"Could not parse table {idx}: {e}")

        return data

    def save_to_csv(self, data: Dict, output_prefix: str = 'ncaa_stats'):
        """
        Save scraped data to CSV files

        Args:
            data (dict): Scraped data from scrape_team_page
            output_prefix (str): Prefix for output files
        """
        if 'error' in data:
            print(f"Cannot save data due to error: {data['error']}")
            return

        for table_data in data['tables']:
            idx = table_data['table_index']
            df = table_data['dataframe']
            filename = f"{output_prefix}_table_{idx}.csv"
            df.to_csv(filename, index=False)
            print(f"Saved to {filename}")

    def save_to_json(self, data: Dict, filename: str = 'ncaa_stats.json'):
        """
        Save scraped data to JSON (without DataFrames)

        Args:
            data (dict): Scraped data
            filename (str): Output filename
        """
        import json

        # Create JSON-serializable version
        json_data = {
            'url': data['url'],
            'title': data.get('title'),
            'team_name': data.get('team_name'),
            'num_tables': len(data['tables']),
            'tables_info': [
                {
                    'table_index': t['table_index'],
                    'shape': t['shape'],
                    'columns': t['columns']
                }
                for t in data['tables']
            ]
        }

        with open(filename, 'w') as f:
            json.dump(json_data, f, indent=2)
        print(f"Saved metadata to {filename}")


def main():
    """Example usage"""
    url = "https://stats.ncaa.org/teams/609897"

    print("NCAA Stats Scraper (Simple Version)")
    print("=" * 50)

    scraper = SimpleNCAAStatsScraper()

    # Scrape the data
    data = scraper.scrape_team_page(url)

    # Check for errors
    if 'error' in data:
        print("\n" + "=" * 50)
        print("SCRAPING FAILED")
        print("=" * 50)
        print(f"Error: {data['error']}")
        print("\nThis might be due to:")
        print("1. The website blocking automated requests")
        print("2. Network connectivity issues")
        print("3. The page requiring JavaScript to load")
        print("\nSuggestion: Try using the Selenium version (ncaa_scraper.py)")
        print("which can handle JavaScript and anti-bot protections.")
        return

    # Print summary
    print("\n" + "=" * 50)
    print("SCRAPING RESULTS")
    print("=" * 50)
    print(f"Team Name: {data.get('team_name', 'N/A')}")
    print(f"Page Title: {data.get('title', 'N/A')}")
    print(f"Number of tables: {len(data['tables'])}")

    # Display preview of each table
    for table_data in data['tables']:
        print(f"\nTable {table_data['table_index']}:")
        print(f"Columns: {table_data['columns']}")
        print(table_data['dataframe'].head())

    # Save to CSV
    if data['tables']:
        print("\n" + "=" * 50)
        print("Saving data...")
        scraper.save_to_csv(data)
        scraper.save_to_json(data)
        print("Done!")
    else:
        print("\nNo tables found to save.")


if __name__ == "__main__":
    main()
