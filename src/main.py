from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from slowapi import Limiter, _rate_limit_exceeded_handler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.schedulers.background import BackgroundScheduler
from src.utils.security import get_api_key, verify_session_token, create_session_token
from src.types.doneBeers import DoneBeer
from src.types.beerdle import DailyBeer
from src.types.recommendation import RecommendationInput
from src.types.beer import Beer
from src.utils.utils import get_db
import random
from datetime import datetime, timezone
from google.cloud import firestore
from fastapi import FastAPI, Request, Depends, HTTPException
import logging
import os
from dotenv import load_dotenv

# Initialize logging and load environment as the very first thing
logging.basicConfig(level=logging.INFO)
print("Starting application script...")
load_dotenv()


# CORS configuration
allowed_origins_str = os.getenv(
    "ALLOWED_ORIGINS",
    "https://beerdle-final-713774466210.europe-west1.run.app,http://localhost:5173"
)
origins = [origin.strip() for origin in allowed_origins_str.split(",")]
print(f'Origins allowed to access API: {origins}')

# Rate limiting configuration
limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/session")
async def session(request: Request):
    token = create_session_token()
    return {
        "statusCode": 200,
        "sessionToken": token
    }


@app.post("/recommendation")
@limiter.limit("5/minute")
async def recommendation(request: Request, recommendation: RecommendationInput, session: str = Depends(verify_session_token)  # , api_key: str = Depends(get_api_key)
                         ):
    # Recommendation logic here
    return {"statusCode": 200, "body": True}


@app.get("/find_all")
@limiter.limit("10/minute")
async def find_all(request: Request, db: firestore.Client = Depends(get_db), session: str = Depends(verify_session_token)  # , api_key: str = Depends(get_api_key)
                   ):
    beers_ref = db.collection("beers")
    beers = [doc.to_dict() for doc in beers_ref.stream()]
    return {"statusCode": 200, "body": beers}


@app.get("/beerdle")
@limiter.limit("60/minute")
async def get_daily_beer(request: Request, db: firestore.Client = Depends(get_db), session: str = Depends(verify_session_token)  # , api_key: str = Depends(get_api_key)
                         ):
    today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    daily_doc = db.collection("todaysBeer").document(today_str).get()

    if not daily_doc.exists:
        return {"error": "No beer selected for today"}

    return {"statusCode": 200, "body": daily_doc.to_dict()}


def update_beer_of_the_day():
    db = get_db()
    try:
        # Clear previous "todaysBeer" entries to keep the collection clean
        # (History is preserved in "doneBeers")
        todays_ref = db.collection("todaysBeer").stream()
        for doc in todays_ref:
            doc.reference.delete()

        today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')

        # 1. Get all names of beers already used
        done_refs = db.collection("doneBeers").stream()
        done_names = [doc.to_dict().get("name") for doc in done_refs]

        # 2. Pick a random beer that hasn't been done yet
        beers_ref = db.collection("beers").stream()
        all_beers = [doc.to_dict() for doc in beers_ref]

        available_beers = [b for b in all_beers if b.get(
            "name") not in done_names]

        # If all beers have been done, fall back to any random beer
        beer_to_select = None
        if available_beers:
            beer_to_select = random.choice(available_beers)
        elif all_beers:
            beer_to_select = random.choice(all_beers)

        if beer_to_select:
            # Update Today's Beer
            beer_to_select['date'] = today_str
            db.collection("todaysBeer").document(today_str).set(beer_to_select)

            # Record in Done Beers
            # We use the date as the document ID to keep track of history
            db.collection("doneBeers").document(today_str).set(beer_to_select)

            print(
                f"New Beer of the Day selected: {beer_to_select.get('name')}")
    except Exception as e:
        print(f"Error updating Beer of the Day: {e}")


@app.on_event("startup")
def startup_event():
    print("Application starting up...")

    # Initialize and start the scheduler during startup
    try:
        scheduler = BackgroundScheduler()
        scheduler.add_job(update_beer_of_the_day, CronTrigger(
            hour=0, minute=0, timezone='UTC'))
        scheduler.start()
        print("Background scheduler started.")
    except Exception as e:
        print(f"Error starting scheduler: {e}")

    try:
        db = get_db()
        today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        print(f"Checking for daily beer for {today_str}...")
        daily_doc = db.collection("todaysBeer").document(today_str).get()

        if not daily_doc.exists:
            print("No beer for today found on startup, selecting one...")
            update_beer_of_the_day()
        else:
            print(f"Daily beer already set: {daily_doc.to_dict().get('name')}")
    except Exception as e:
        print(f"Error during startup_event database check: {e}")
