from google.cloud import firestore
import os
from dotenv import load_dotenv

load_dotenv()

# For local development, GOOGLE_APPLICATION_CREDENTIALS should point to your service account JSON file.
# In production (Cloud Run), it will be handled automatically by the service account.
db = firestore.Client()

def get_db():
    return db