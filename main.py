import argparse
from scraper.google_maps_scraper import GoogleMapsScraper
from crawler.website_crawler import WebsiteCrawler
from utils.logger import logger

def main():
    parser = argparse.ArgumentParser(description="Contractor Leads Scraper Suite")
    parser.add_argument("--mode", choices=["scrape", "crawl"], required=True, 
                        help="Mode of operation: 'scrape' for Google Maps, 'crawl' for website emails.")
    parser.add_argument("--city", help="Optional city constraint for scraping", default=None)
    
    args = parser.parse_args()

    if args.mode == "scrape":
        logger.info("Initializing Google Maps Scraper...")
        scraper = GoogleMapsScraper()
        scraper.run(target_city=args.city)
        
    elif args.mode == "crawl":
        logger.info("Initializing Website Crawler...")
        crawler = WebsiteCrawler()
        crawler.run(target_city=args.city)

if __name__ == "__main__":
    main()
