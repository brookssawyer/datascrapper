#!/usr/bin/env python3
"""
NCAA Stats Scraper
Scrapes team statistics from stats.ncaa.org
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


class NCAAStatsScraper:
    """Scraper for NCAA statistics website"""

    def __init__(self, headless=True):
        """
        Initialize the scraper

        Args:
            headless (bool): Run browser in headless mode
        """
        self.headless = headless
        self.driver = None

    def _setup_driver(self):
        """Set up the Selenium WebDriver"""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument('--headless')

        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)

    def scrape_team_page(self, url):
        """
        Scrape data from a team statistics page

        Args:
            url (str): URL of the team page

        Returns:
            dict: Scraped data including team info and statistics
        """
        if not self.driver:
            self._setup_driver()

        print(f"Fetching: {url}")
        self.driver.get(url)

        # Wait for page to load
        time.sleep(3)

        # Get page source and parse with BeautifulSoup
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')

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
                    'shape': df.shape
                })
                print(f"Table {idx}: {df.shape[0]} rows x {df.shape[1]} columns")
            except Exception as e:
                print(f"Could not parse table {idx}: {e}")

        # Extract additional info from the page
        info_div = soup.find('div', {'class': 'card'})
        if info_div:
            data['additional_info'] = info_div.get_text(strip=True)

        return data

    def save_to_csv(self, data, output_prefix='ncaa_stats'):
        """
        Save scraped data to CSV files

        Args:
            data (dict): Scraped data from scrape_team_page
            output_prefix (str): Prefix for output files
        """
        for table_data in data['tables']:
            idx = table_data['table_index']
            df = table_data['dataframe']
            filename = f"{output_prefix}_table_{idx}.csv"
            df.to_csv(filename, index=False)
            print(f"Saved to {filename}")

    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


def main():
    """Example usage"""
    url = "https://stats.ncaa.org/teams/609897"

    print("NCAA Stats Scraper")
    print("=" * 50)

    with NCAAStatsScraper(headless=True) as scraper:
        # Scrape the data
        data = scraper.scrape_team_page(url)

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
            print(table_data['dataframe'].head())

        # Save to CSV
        print("\n" + "=" * 50)
        print("Saving data to CSV files...")
        scraper.save_to_csv(data)
        print("Done!")


if __name__ == "__main__":
    main()
