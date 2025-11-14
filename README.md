# NCAA Stats Scraper

A Python web scraper for extracting team statistics from stats.ncaa.org.

## Overview

This project provides two scraper implementations:

1. **Selenium Version** (`ncaa_scraper.py`) - Recommended
   - Uses browser automation to bypass anti-bot protections
   - Handles JavaScript-heavy pages
   - More reliable for the NCAA stats website

2. **Simple Version** (`ncaa_scraper_simple.py`)
   - Uses requests library
   - Lightweight but may be blocked by anti-bot protections

**Note:** The NCAA stats website blocks simple HTTP requests with 403 errors, so the Selenium version is strongly recommended.

## Features

- Scrapes team statistics pages from NCAA stats website
- Handles anti-bot protections using Selenium WebDriver
- Extracts all tables from the page
- Saves data to CSV files
- Docker support for easy deployment
- Context manager support for clean resource management

## Quick Start

### Docker (Easiest)

```bash
docker build -t ncaa-scraper .
docker run --rm -v $(pwd):/app ncaa-scraper
```

### Local Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure you have Chrome or Chromium installed on your system.

3. Run the scraper:
```bash
python ncaa_scraper.py
```

## Usage

### Basic Usage

Run the scraper with the default URL:

```bash
python ncaa_scraper.py
```

### Custom Usage

```python
from ncaa_scraper import NCAAStatsScraper

# Use as context manager
with NCAAStatsScraper(headless=True) as scraper:
    # Scrape a team page
    data = scraper.scrape_team_page("https://stats.ncaa.org/teams/609897")

    # Print results
    print(f"Team: {data.get('team_name')}")
    print(f"Found {len(data['tables'])} tables")

    # Save to CSV
    scraper.save_to_csv(data, output_prefix='my_team_stats')
```

### Options

- `headless=True`: Run browser in headless mode (no GUI)
- `headless=False`: Show browser window (useful for debugging)

## Output

The scraper creates CSV files for each table found on the page:
- `ncaa_stats_table_0.csv`
- `ncaa_stats_table_1.csv`
- etc.

## Data Structure

The `scrape_team_page()` method returns a dictionary with:
- `url`: The scraped URL
- `title`: Page title
- `team_name`: Team name from page header
- `tables`: List of table data with pandas DataFrames
- `additional_info`: Additional information from the page

## Requirements

- Python 3.7+
- Chrome/Chromium browser
- See `requirements.txt` for Python packages

## Detailed Usage

For more detailed usage instructions, troubleshooting, and advanced examples, see [USAGE.md](USAGE.md).

## Project Structure

```
datascrapper/
├── ncaa_scraper.py           # Main Selenium-based scraper (recommended)
├── ncaa_scraper_simple.py    # Simple requests-based scraper
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose configuration
├── README.md               # This file
├── USAGE.md                # Detailed usage guide
└── .gitignore             # Git ignore rules
```

## Notes

- The NCAA stats website has anti-bot protections, which is why we use Selenium instead of simple HTTP requests
- The scraper includes delays to avoid rate limiting
- Use responsibly and respect the website's terms of service
- See USAGE.md for troubleshooting common issues
