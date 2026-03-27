import re
import requests
import time
from bs4 import BeautifulSoup
from config.settings import TIMEOUT
from utils.logger import logger

class EmailExtractor:
    """
    Extracts emails and checks for contact forms from web pages using regex.
    """
    def __init__(self):
        # Improved regex to handle standard, [at], and (at) formats
        # We'll normalize these later.
        self.email_pattern = re.compile(
            r'[A-Za-z0-9._%+-]+(?:\s*@\s*|\s*\[at\]\s*|\s*\(at\)\s*)[A-Za-z0-9.-]+\.[A-Za-z]{2,}', 
            re.IGNORECASE
        )
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.invalid_prefixes = ['example', 'test', 'email', 'name', 'yourname']

    def is_valid_email(self, email):
        """Checks if the email is a common dummy email."""
        local_part = email.split('@')[0].lower()
        if local_part in self.invalid_prefixes:
            return False
        if "example.com" in email.lower() or "test.com" in email.lower():
            return False
        return True

    def normalize_email(self, email):
        """Converts extracted text into standard email format."""
        email = email.lower().strip()
        email = re.sub(r'\s*\[at\]\s*', '@', email)
        email = re.sub(r'\s*\(at\)\s*', '@', email)
        email = re.sub(r'\s+', '', email)
        return email

    def fetch_page(self, url, retries=0):
        """Fetches HTML with timeout and retry."""
        for attempt in range(retries + 1):
            try:
                response = requests.get(url, headers=self.headers, timeout=TIMEOUT)
                if response.status_code == 200:
                    return response.text
                if response.status_code in [403, 404]:
                    # No point retrying these usually
                    break
            except requests.RequestException as e:
                logger.debug(f"Attempt {attempt+1}: Error fetching {url}: {str(e)}")
            
            if attempt < retries:
                time.sleep(2)
        return None

    def analyze_page(self, html):
        """
        Parses HTML to find valid emails and checks for a contact form.
        Returns: (list_of_emails, has_contact_form)
        """
        if not html:
            return [], False

        soup = BeautifulSoup(html, 'html.parser')
        emails_found = set()
        
        # 1. Look for mailto links first (more reliable)
        for a in soup.find_all('a', href=True):
            if a['href'].lower().startswith('mailto:'):
                potential_email = a['href'][7:].split('?')[0].strip()
                potential_email = self.normalize_email(potential_email)
                if self.is_valid_email(potential_email):
                    emails_found.add(potential_email)
        
        # 2. Extract text and use Regex
        text = " ".join(soup.stripped_strings)
        matches = self.email_pattern.findall(text)
        for match in matches:
            normalized = self.normalize_email(match)
            if self.is_valid_email(normalized) and not normalized.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                emails_found.add(normalized)

        # 3. Contact form detection
        has_contact_form = False
        forms = soup.find_all('form')
        for form in forms:
            # Check for <input type="email"> or similar name traits
            if form.find('input', type=lambda t: t and t.lower() == 'email') or \
               form.find('input', attrs={'name': re.compile(r'email', re.I)}):
                has_contact_form = True
                break

        return list(emails_found), has_contact_form

if __name__ == "__main__":
    extractor = EmailExtractor()
    test_html = '<html><body>info [at] domain.com <form><input type="email"></form><a href="mailto:real@company.ca">Contact</a></body></html>'
    print(extractor.analyze_page(test_html))
