# Google Maps Scraper & Lead Generator

A production-ready Python tool built to automatically scrape local contractors directly from Google Maps using SerpApi, followed by a smart web crawler that visits their websites to extract verified contact email addresses.

## Features
- **Targeted Map Scraping**: Extracts bulk local business data matching strict category/name filters directly from Google Maps. Drops irrelevant categories (e.g. general painters caught in a 'fence contractor' search).
- **Smart Website Crawling**: Visits discovered business websites recursively, checks internal pages (`/about`, `/contact`), and pulls valid emails using Regex.
- **Intelligent Deduplication**: Automatically deduplicates leads by their URL or phone number.
- **Resilient Execution**: Automatically skips already processed cities to preserve API credits.
- **API Key Auto-Rotation**: Supply multiple SerpApi keys; the tool seamlessly switches to the next key if you run out of searches or hit a rate limit.
- **CLI Control**: Granular command-line arguments allow you to scrape/crawl everything at once, or focus on a single city.

## Requirements
- Python 3.9+
- A [SerpApi](https://serpapi.com/) Account Key

## Installation
1. Clone the repository to your local machine.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Add your API key(s) to a `.env` file in the root directory. Separate multiple keys with a comma.
   ```env
   SERPAPI_KEY=your_key_here,your_second_key_here
   ```

## Usage

The application operates in two distinct phases to provide a safe, resumable pipeline.

### Step 1: Scrape Business Listings
This uses SerpApi to extract the raw names, phones, and websites from Google Maps. The data is saved to `data/raw_businesses/`.

```bash
# Scrape ALL cities configured in config/cities.py
python main.py --mode scrape

# Scrape a specific city only
python main.py --mode scrape --city Markham
```

### Step 2: Extract Emails
This step uses normal HTTP requests to visit every website found in Step 1, navigating the sites to find and extract emails. The clean, finalized leads are saved to `data/contractor_emails/`.

```bash
# Crawl ALL cities that have a raw_businesses CSV
python main.py --mode crawl

# Crawl a specific city only
python main.py --mode crawl --city Markham
```

## Data Protection
Your `data/` folder, `venv/`, and `.env` files are fully protected by the `.gitignore` configuration and will not be pushed to version control.
