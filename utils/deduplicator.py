class Deduplicator:
    def __init__(self):
        self.seen_phones = set()
        self.seen_websites = set()

    def is_duplicate(self, business):
        phone = str(business.get('phone', '')).strip()
        website = str(business.get('website', '')).lower().strip()
        
        # If both are empty, we can't reliably deduplicate, so we allow it
        if not phone and not website:
            return False
            
        is_dup = False
        if phone and phone in self.seen_phones:
            is_dup = True
        if website and website in self.seen_websites:
            is_dup = True
            
        if not is_dup:
            if phone: self.seen_phones.add(phone)
            if website: self.seen_websites.add(website)
            
        return is_dup

    def clear(self):
        self.seen_phones.clear()
        self.seen_websites.clear()
