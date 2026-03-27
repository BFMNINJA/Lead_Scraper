import os

# Scraper Settings
REQUEST_DELAY = 1.0  # seconds
MAX_PAGES = 5
TIMEOUT = 10         # seconds for requests
MAX_RETRIES = 3      # retries for failed requests

# Output Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_BUSINESSES_DIR = os.path.join(DATA_DIR, "raw_businesses")
CONTRACTOR_EMAILS_DIR = os.path.join(DATA_DIR, "contractor_emails")

# Ensure directories exist
os.makedirs(RAW_BUSINESSES_DIR, exist_ok=True)
os.makedirs(CONTRACTOR_EMAILS_DIR, exist_ok=True)
