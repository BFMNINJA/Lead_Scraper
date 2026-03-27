import time
import os
import argparse
from config.cities import CITIES
from config.keywords import KEYWORDS
from config.settings import REQUEST_DELAY
from scraper.serpapi_client import SerpApiClient
from utils.csv_manager import save_raw_business
from utils.logger import logger, log_progress
from utils.deduplicator import Deduplicator

class GoogleMapsScraper:
    def __init__(self):
        self.client = SerpApiClient()
        self.deduplicator = Deduplicator()

    def run(self, target_city=None):
        logger.info("Starting Google Maps Scraper...")
        
        cities_to_scrape = CITIES
        if target_city:
            # Filter cities to match the provided argument (case-insensitive)
            filtered = [c for c in CITIES if target_city.lower() in c.lower()]
            if not filtered:
                logger.error(f"City '{target_city}' not found in config/cities.py. Please check the name.")
                return
            cities_to_scrape = filtered
            logger.info(f"Filtering scrape to city: {cities_to_scrape}")

        from config.settings import RAW_BUSINESSES_DIR
        from utils.csv_manager import _get_safe_filename

        for city in cities_to_scrape:
            # Check if city already scraped
            city_filename = _get_safe_filename(city)
            city_filepath = os.path.join(RAW_BUSINESSES_DIR, city_filename)
            if os.path.exists(city_filepath):
                # Ensure it's not empty/just created by another process, or just trust the existence
                logger.info(f"--- SKIPPING CITY: {city} (Already Scraped) ---")
                continue

            logger.info(f"--- SCRAPING CITY: {city} ---")
            
            # We keep deduplicator across keywords in the same city to avoid duplicates 
            self.deduplicator.clear()
            
            for keyword in KEYWORDS:
                query = f"{keyword} in {city}"
                logger.info(f"Processing Keyword: {keyword}")
                
                normalized_results = self.client.search_google_maps(query, city, keyword)
                
                final_data = []
                for business in normalized_results:
                    # Filter unrelated businesses out early
                    valid_keywords = ['fence', 'fencing', 'deck', 'decking']
                    b_name = str(business.get("business_name", "")).lower()
                    b_type = str(business.get("type", "")).lower()
                    
                    is_relevant = any(k in b_name or k in b_type for k in valid_keywords)
                    if not is_relevant:
                        continue

                    # Deduplicate by website OR phone as requested
                    if not self.deduplicator.is_duplicate(business):
                        final_data.append(business)
                
                logger.info(f"Total scraped: {len(normalized_results)} | Total after filtering: {len(final_data)}")
                
                if final_data:
                    filepath = save_raw_business(city, final_data)
                    log_progress(city, keyword, len(final_data))
                    logger.info(f"Written to CSV: {filepath}")
                else:
                    logger.info(f"No new businesses found for '{keyword}' in {city}")
                
                # Respect request delay between keywords
                time.sleep(REQUEST_DELAY)
            
            # Optional: extra delay between cities
            time.sleep(REQUEST_DELAY)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Google Maps Scraper for Contractors")
    parser.add_argument("--city", help="Optional city name to filter the scrape", default=None)
    args = parser.parse_args()

    scraper = GoogleMapsScraper()
    scraper.run(target_city=args.city)
