import os
import hmac
import hashlib
import base64
import time
from dotenv import load_dotenv
from fastapi import Security, HTTPException, status, Header
from fastapi.security.api_key import APIKeyHeader

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_KEY_NAME = "X-API-Key"
SESSION_SECRET = os.getenv("API_SECRET", "default_secret_change_me")

api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


def create_session_token():
    # Create a payload (e.g., current timestamp)
    timestamp = str(int(time.time())).encode()
    # Sign the payload
    signature = hmac.new(SESSION_SECRET.encode(),
                         timestamp, hashlib.sha256).digest()
    # Combine and encode
    return base64.urlsafe_b64encode(timestamp + signature).decode()


async def verify_session_token(x_session_token: str = Header(None)):
    print(f"Verifying session token: {x_session_token}")
    if not x_session_token:
        print("Session token missing")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session token missing."
        )

    try:
        decoded = base64.urlsafe_b64decode(x_session_token.encode())
        timestamp = decoded[:10]  # timestamp is 10 digits
        signature = decoded[10:]

        # Verify signature
        expected_signature = hmac.new(
            SESSION_SECRET.encode(), timestamp, hashlib.sha256).digest()

        if not hmac.compare_digest(signature, expected_signature):
            print(f"Invalid signature for token: {x_session_token}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Invalid session token.")

        # Optional: Check if token is expired (e.g., older than 1 hour)
        if int(time.time()) - int(timestamp.decode()) > 3600:
            print(f"Token expired: {x_session_token}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Session expired.")

        return x_session_token
    except Exception as e:
        print(f"Error decoding token: {e}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Invalid session token format.")


async def get_api_key(api_key_header: str = Security(api_key_header)):
    print(f"Verifying API key: {api_key_header}")
    if not API_KEY:
        print("API_KEY not set in env")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API Key is not configured on the server."
        )

    if api_key_header == API_KEY:
        return api_key_header

    print(f"Invalid API key: Expected {API_KEY}, got {api_key_header}")
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Invalid or missing API Key.",
    )
