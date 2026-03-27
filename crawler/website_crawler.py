import os
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
from config.settings import RAW_BUSINESSES_DIR, REQUEST_DELAY, MAX_RETRIES, CONTRACTOR_EMAILS_DIR
from crawler.email_extractor import EmailExtractor
from utils.csv_manager import save_email_result
from utils.logger import logger

class WebsiteCrawler:
    """
    Crawls websites from raw business CSVs to extract emails and detect contact forms.
    """
    def __init__(self):
        self.extractor = EmailExtractor()
        # Common paths to check
        self.sub_pages = ['/contact', '/contact-us', '/about', '/about-us']
        # Keywords for finding additional links
        self.discovery_keywords = ['contact', 'about', 'service', 'quote', 'get-in-touch']

    def normalize_url(self, url):
        """Ensures URL has standard scheme and no trailing slash."""
        url = url.strip()
        if not url.startswith('http'):
             url = 'https://' + url
        if url.endswith('/'):
             url = url[:-1]
        return url

    def extract_internal_links(self, html, base_url):
        """Finds links pointing to the same domain matching discovery keywords."""
        if not html: return []
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            text = a.get_text().lower()
            
            # Check if text or href matches keywords
            if any(k in href.lower() or k in text for k in self.discovery_keywords):
                # Normalize link
                if href.startswith('/'):
                    links.append(base_url + href)
                elif href.startswith(base_url):
                    links.append(href)
        return list(set(links)) # Unique matching links

    def process_city_file(self, filename):
        filepath = os.path.join(RAW_BUSINESSES_DIR, filename)
        if not os.path.isfile(filepath):
            return
            
        logger.info(f"--- CRAWLING FOR CITY DATA: {filename} ---")
        try:
            df = pd.read_csv(filepath)
            if 'website' not in df.columns:
                logger.error(f"No 'website' column in {filename}")
                return
        except Exception as e:
            logger.error(f"Failed to read {filename}: {e}")
            return

        city_ref = filename.replace("_businesses.csv", "")
        results = []
        
        # Load existing crawled websites to avoid duplicates
        output_filepath = os.path.join(CONTRACTOR_EMAILS_DIR, f"{city_ref}_emails.csv")
        processed_websites = set()
        if os.path.exists(output_filepath):
            try:
                existing_df = pd.read_csv(output_filepath)
                if 'Website' in existing_df.columns:
                    for w in existing_df['Website'].dropna():
                        cleaned_w = str(w).strip().lower()
                        if cleaned_w:
                            processed_websites.add(cleaned_w)
                            processed_websites.add(self.normalize_url(cleaned_w).lower())
            except Exception as e:
                logger.error(f"Failed to read existing emails file for {city_ref}: {e}")

        
        # Metrics
        processed_count = 0
        emails_found_count = 0
        failures_count = 0
        
        for index, row in df.iterrows():
            raw_website = str(row.get('website', '')).strip()
            if not raw_website or raw_website.lower() in ('nan', 'none'):
                 logger.info(f"Skipping {row.get('business_name')} - No website provided")
                 continue
                 
            base_url = self.normalize_url(raw_website)
            
            # Skip if already processed
            if base_url.lower() in processed_websites or raw_website.lower() in processed_websites:
                 logger.info(f"Skipping {row.get('business_name')} - Already crawled ({base_url})")
                 continue
                 
            processed_count += 1
            logger.info(f"Visiting: {base_url} ({row.get('business_name', 'Unknown')})")
            
            all_emails = set()
            has_form = False
            error_msg = ""
            crawled = False

            # 1. Try homepage with HTTPS
            html = self.extractor.fetch_page(base_url, retries=MAX_RETRIES)
            
            # 2. Fallback to HTTP if HTTPS fails
            if not html and base_url.startswith('https://'):
                logger.debug("HTTPS failed, falling back to HTTP...")
                http_url = base_url.replace('https://', 'http://')
                html = self.extractor.fetch_page(http_url, retries=MAX_RETRIES)
                if html: base_url = http_url # Update base to HTTP for subpages

            if html:
                crawled = True
                emails, form = self.extractor.analyze_page(html)
                all_emails.update(emails)
                if form: has_form = True
                
                # 3. Try discovered or predefined subpages if needed
                if not all_emails:
                    discovered_links = self.extract_internal_links(html, base_url)
                    standard_links = [f"{base_url}{path}" for path in self.sub_pages]
                    
                    # Combine and prioritize discovered links
                    links_to_check = list(set(standard_links + discovered_links))
                    
                    for link in links_to_check[:5]: # Cap at 5 pages
                        time.sleep(REQUEST_DELAY)
                        logger.debug(f"Checking subpage: {link}")
                        sub_html = self.extractor.fetch_page(link, retries=1)
                        if sub_html:
                             e, f = self.extractor.analyze_page(sub_html)
                             all_emails.update(e)
                             if f: has_form = True
                             if all_emails:
                                 break # Stop as soon as we find emails
            else:
                 error_msg = "Connection or Timeout Error"

            if not all_emails and crawled:
                 error_msg = "No Email Found"
                 
            if error_msg:
                 failures_count += 1
            if all_emails:
                 emails_found_count += 1

            # Combine found emails
            email_string = ", ".join(list(all_emails))

            result_entry = {
                "Name": row.get('business_name', ''),
                "City": row.get('city', city_ref.capitalize()),
                "Website": base_url,
                "Email": email_string,
                "Phone": row.get('phone', ''),
                "Address": row.get('address', ''),
                "Rating": row.get('rating', ''),
                "Reviews": row.get('review_count', ''),
                "HasContactForm": has_form,
                "EmailsFoundCount": len(all_emails),
                "Crawled": crawled,
                "Error": error_msg
            }
            results.append(result_entry)
            
            # Respect delay between domains
            time.sleep(REQUEST_DELAY)

        if results:
            saved_path = save_email_result(city_ref, results)
            logger.info(f"Saved {len(results)} email records to {saved_path}")
            # Import dynamically to avoid circular import issues previously
            from utils.logger import log_crawl_progress
            log_crawl_progress(city_ref, processed_count, emails_found_count, failures_count)
        else:
            logger.info(f"No websites processed for {filename}")

    def run(self, target_city=None):
        logger.info("Starting Website Crawler...")
        if not os.path.exists(RAW_BUSINESSES_DIR):
            logger.error(f"Raw businesses directory not found: {RAW_BUSINESSES_DIR}")
            return
            
        files = [f for f in os.listdir(RAW_BUSINESSES_DIR) if f.endswith('_businesses.csv')]
        if not files:
            logger.info("No raw business CSV files found to crawl. Plase run scraper first.")
            return

        # Filter by city if provided
        if target_city:
            target_city_lower = target_city.lower()
            filtered_files = [f for f in files if target_city_lower in f.lower()]
            if not filtered_files:
                logger.error(f"City '{target_city}' not found in any raw data files. Check if you scraped it first.")
                return
            logger.info(f"Filtering crawler to city: {target_city}")
            files = filtered_files
            
        for file in files:
            self.process_city_file(file)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Website Crawler for Contractors")
    parser.add_argument("--city", help="Optional city name to filter the crawl", default=None)
    args = parser.parse_args()

    crawler = WebsiteCrawler()
    crawler.run(target_city=args.city)
