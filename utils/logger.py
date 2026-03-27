import logging
import sys

def setup_logger():
    logger = logging.getLogger("google_maps_scraper")
    logger.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    
    return logger

logger = setup_logger()

def log_progress(city, keyword, count):
    logger.info(f"CITY: {city} | KEYWORD: {keyword} | FOUND: {count}")

def log_crawl_progress(city, processed, emails_found, failures):
    logger.info(
        f"CRAWL COMPLETE => CITY: {city} | PROCESSED: {processed} | "
        f"EMAILS FOUND: {emails_found} | FAILURES: {failures}"
    )
