import os
import time
from serpapi import GoogleSearch
from dotenv import load_dotenv
from utils.logger import logger

load_dotenv()

class SerpApiClient:
    def __init__(self):
        keys_env = os.getenv("SERPAPI_KEY", "")
        self.api_keys = [k.strip() for k in keys_env.split(",") if k.strip()]
        self.current_key_index = 0
        if not self.api_keys:
            logger.warning("SERPAPI_KEY not found in environment variables. Set it in .env")

    def get_current_key(self):
        if self.current_key_index < len(self.api_keys):
            return self.api_keys[self.current_key_index]
        return None

    def search_google_maps(self, query, city, keyword):
        """
        Scrapes Google Maps results for a query.
        Handles pagination automatically.
        """
        results = []
        params = {
            "engine": "google_maps",
            "q": query,
            "type": "search"
        }

        while True:
            current_key = self.get_current_key()
            if not current_key:
                logger.error("No valid SerpApi keys remaining!")
                break
                
            params["api_key"] = current_key

            try:
                search = GoogleSearch(params)
                data = search.get_dict()

                if "error" in data:
                    err_msg = str(data['error']).lower()
                    if "out of searches" in err_msg or "invalid api key" in err_msg or "unauthorized" in err_msg:
                        logger.warning(f"SerpApi Error: {data['error']} - Switching to next API key...")
                        self.current_key_index += 1
                        continue # Retry same query with new key
                    else:
                        logger.error(f"SerpApi Error: {data['error']}")
                        break

                local_results = data.get("local_results", [])
                if not local_results:
                    break

                for entry in local_results:
                    normalized = {
                        "business_name": entry.get("title"),
                        "type": entry.get("type"),
                        "address": entry.get("address"),
                        "phone": entry.get("phone"),
                        "website": entry.get("website"),
                        "rating": entry.get("rating"),
                        "review_count": entry.get("reviews"),
                        "google_maps_link": entry.get("place_id_search") or entry.get("link"),
                        "city": city,
                        "keyword": keyword
                    }
                    results.append(normalized)

                # Check for next page
                if "serpapi_pagination" in data and "next" in data["serpapi_pagination"]:
                    # For Google Maps, SerpApi usually provides a 'next' URL or we use 'start'
                    # The 'next' token is preferred if available.
                    params["start"] = data["serpapi_pagination"].get("next_page_token")
                    if not params["start"]:
                        # Fallback to offset if token not present
                        params["start"] = len(results)
                    
                    time.sleep(1) # Small delay between pages
                else:
                    break

            except Exception as e:
                logger.error(f"SerpApi request failed: {str(e)}")
                break

        return results
