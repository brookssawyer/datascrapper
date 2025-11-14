# NCAA Stats Scraper - Usage Guide

The NCAA stats website (stats.ncaa.org) has anti-bot protections that block simple HTTP requests with 403 errors. This project provides two scraper versions:

## Scraper Versions

### 1. Selenium Version (Recommended)
**File:** `ncaa_scraper.py`
- Uses browser automation to bypass anti-bot protections
- Requires Chrome/Chromium installed
- More reliable for protected websites
- Can handle JavaScript-heavy pages

### 2. Simple Version
**File:** `ncaa_scraper_simple.py`
- Uses requests library
- Lightweight and fast
- May not work for sites with strong anti-bot protections (like NCAA stats)

## Installation Options

### Option 1: Local Installation

#### Prerequisites
- Python 3.7+
- Chrome or Chromium browser

#### Steps
```bash
# Install dependencies
pip install -r requirements.txt

# Run the scraper
python ncaa_scraper.py
```

### Option 2: Docker (Recommended)

Docker includes all dependencies including Chromium:

```bash
# Build the Docker image
docker build -t ncaa-scraper .

# Run the scraper
docker run --rm -v $(pwd)/output:/app/output ncaa-scraper

# Or use docker-compose
docker-compose up
```

### Option 3: Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Run the scraper
python ncaa_scraper.py
```

## Customizing the Scraper

### Scraping a Different Team

Edit the URL in the main() function of either scraper:

```python
def main():
    url = "https://stats.ncaa.org/teams/YOUR_TEAM_ID"
    # ... rest of code
```

### Using as a Library

```python
from ncaa_scraper import NCAAStatsScraper

# Create scraper instance
with NCAAStatsScraper(headless=True) as scraper:
    # Scrape multiple teams
    teams = [
        "https://stats.ncaa.org/teams/609897",
        "https://stats.ncaa.org/teams/609898",
        "https://stats.ncaa.org/teams/609899"
    ]

    for team_url in teams:
        data = scraper.scrape_team_page(team_url)
        team_id = team_url.split('/')[-1]
        scraper.save_to_csv(data, output_prefix=f'team_{team_id}')
```

### Debugging

Run with browser visible (not headless):

```python
scraper = NCAAStatsScraper(headless=False)
```

This will show the browser window so you can see what's happening.

## Output Files

The scraper creates CSV files for each table found:
- `ncaa_stats_table_0.csv` - First table
- `ncaa_stats_table_1.csv` - Second table
- etc.

## Troubleshooting

### 403 Forbidden Error
- The simple version will likely get blocked
- Use the Selenium version instead
- Make sure you're running with Chrome/Chromium available

### ChromeDriver Issues
- The scraper uses `webdriver-manager` to automatically download ChromeDriver
- If you have issues, you can manually download ChromeDriver matching your Chrome version

### Timeout Errors
- Increase the wait time in the scraper
- Check your internet connection
- The NCAA site might be down or blocking your IP

### No Tables Found
- The page structure might have changed
- Verify the URL is correct
- Check if the page requires login

## Rate Limiting

To avoid being blocked:
- Add delays between requests
- Don't scrape too many pages rapidly
- Respect robots.txt
- Consider caching results

Example with delays:
```python
import time

for url in urls:
    data = scraper.scrape_team_page(url)
    scraper.save_to_csv(data)
    time.sleep(5)  # Wait 5 seconds between requests
```

## Legal and Ethical Considerations

- Check the website's Terms of Service
- Respect robots.txt
- Don't overload the server
- Use scraped data responsibly
- Consider using official APIs if available
