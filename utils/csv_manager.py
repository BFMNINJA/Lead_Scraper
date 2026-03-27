import os
import pandas as pd
from config.settings import RAW_BUSINESSES_DIR, CONTRACTOR_EMAILS_DIR

def _get_safe_filename(city):
    return city.lower().replace(", ", "_").replace(" ", "_").split("_ontario")[0] + "_businesses.csv"

def save_raw_business(city, data):
    """
    Saves business data to a CSV named after the city.
    data: list of dictionaries
    """
    if not data:
        return
        
    filename = _get_safe_filename(city)
    filepath = os.path.join(RAW_BUSINESSES_DIR, filename)
    
    df = pd.DataFrame(data)
    
    # Define column order as requested
    columns = [
        "business_name", "type", "address", "phone", "website", 
        "rating", "review_count", "google_maps_link", 
        "city", "keyword"
    ]
    
    # Ensure all columns exist, fill missing with empty string
    for col in columns:
        if col not in df.columns:
            df[col] = ""
            
    df = df[columns]
    
    if os.path.exists(filepath):
        # Append without header
        df.to_csv(filepath, mode='a', index=False, header=False)
    else:
        # Create new with header
        df.to_csv(filepath, index=False)
    
    return filepath

def save_email_result(city, data):
    """
    Saves email results to a CSV named after the city.
    """
    if not data:
        return
        
    filename = _get_safe_filename(city).replace("_businesses.csv", "_emails.csv")
    filepath = os.path.join(CONTRACTOR_EMAILS_DIR, filename)
    
    df = pd.DataFrame(data)
    
    # Define column order as requested
    columns = [
        "Name", "City", "Website", "Email", "Phone", 
        "Address", "Rating", "Reviews", "HasContactForm",
        "EmailsFoundCount", "Crawled", "Error"
    ]
    
    # Ensure all columns exist, fill missing with empty string
    for col in columns:
        if col not in df.columns:
            df[col] = ""
            
    df = df[columns]
    
    if os.path.exists(filepath):
        df.to_csv(filepath, mode='a', index=False, header=False)
    else:
        df.to_csv(filepath, index=False)
    
    return filepath
