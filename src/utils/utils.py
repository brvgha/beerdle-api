from google.cloud import firestore
import os
from dotenv import load_dotenv

load_dotenv()

# For local development, GOOGLE_APPLICATION_CREDENTIALS should point to your service account JSON file.
# In production (Cloud Run), it will be handled automatically by the service account.
_db = None

def get_db():
    global _db
    if _db is None:
        try:
            # For local development, GOOGLE_APPLICATION_CREDENTIALS should point to your service account JSON file.
            # In production (Cloud Run), it will be handled automatically by the service account.
            _db = firestore.Client()
        except Exception as e:
            print(f"Error initializing Firestore client: {e}")
            raise e
    return _db