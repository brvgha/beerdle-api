import json
import os
from google.cloud import firestore

# How to use:
# 1. Download your Firebase service account JSON key.
# 2. Set the environment variable GOOGLE_APPLICATION_CREDENTIALS to the path of that JSON file.
#    Example (Windows PowerShell): $env:GOOGLE_APPLICATION_CREDENTIALS="C:\path\to\service-account.json"
# 3. Run this script: python upload_beers.py

def upload_json_to_firestore(json_file_path, collection_name):
    db = firestore.Client()
    
    with open(json_file_path, 'r') as f:
        data = json.load(f)
    
    # Assuming the JSON has a root key like 'beers' as seen in the sample
    beers = data.get('beers', [])
    
    if not beers and isinstance(data, list):
        beers = data

    print(f"Uploading {len(beers)} documents to collection '{collection_name}'...")
    
    batch = db.batch()
    count = 0
    for beer in beers:
        # Use name as document ID or let Firestore generate one
        # If name is used, it replaces existing docs with same name
        doc_ref = db.collection(collection_name).document() # Random ID
        # doc_ref = db.collection(collection_name).document(beer['name']) # Named ID
        batch.set(doc_ref, beer)
        count += 1
        
        # Firestore batch supports up to 500 operations
        if count % 500 == 0:
            batch.commit()
            batch = db.batch()
            print(f"Committed {count} documents...")

    batch.commit()
    print(f"Successfully uploaded {count} documents.")

if __name__ == "__main__":
    JSON_PATH = "../data/beers.json" # Adjust path as needed
    COLLECTION = "beers"
    
    # Handle absolute path for data if needed
    if not os.path.exists(JSON_PATH):
        # Fallback to absolute path provided in info
        JSON_PATH = r"c:\Users\brugh\OneDrive\Documents\Coding\data\beers.json"

    if os.path.exists(JSON_PATH):
        upload_json_to_firestore(JSON_PATH, COLLECTION)
    else:
        print(f"Error: Could not find {JSON_PATH}")
