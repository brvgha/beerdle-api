from fastapi import FastAPI, File, UploadFile, Request, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from datetime import datetime, timezone
import logging

from src.utils.utils import get_db, SessionLocal, engine, Base
from src.types.beer import Beer
from src.types.recommendation import RecommendationInput
from src.types.beerdle import DailyBeer
from src.types.doneBeers import DoneBeer

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import func

load_dotenv()

origins = [
    "http://localhost",
    "http://localhost:8000",
    "*"
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/recommendation")
async def recommendation(recommendation: RecommendationInput):
    print(f"Recommendation received")
    return {"statusCode" : 200, "body" : True}

@app.get("/find_all")
async def find_all(db: Session = Depends(get_db)):
    beers = db.query(Beer).all()
    return {"statusCode": 200, "body": beers}

@app.get("/beerdle")
async def get_daily_beer(db: Session = Depends(get_db)):
    today = datetime.now(timezone.utc).date()

    daily = db.query(DailyBeer).filter(DailyBeer.date == today).first()
    if not daily:
        return {"error": "No beer selected for today"}
        
    return {"statusCode": 200, "body": daily}

def update_beer_of_the_day():
    db = SessionLocal()
    try:
        # 1. Get all names of beers already used
        done_names = [row[0] for row in db.query(DoneBeer.name).all()]
        
        # 2. Pick a random beer that hasn't been done yet
        random_beer = db.query(Beer).filter(Beer.name.notin_(done_names)).order_by(func.rand()).first()
        
        # If all beers have been done, fall back to any random beer
        if not random_beer:
            random_beer = db.query(Beer).order_by(func.rand()).first()
            
        if random_beer:
            today = datetime.now(timezone.utc).date()
            
            # Update Today's Beer
            new_daily = DailyBeer(
                date=today, 
                name=random_beer.name, 
                alias=random_beer.alias, 
                type=random_beer.type, 
                origin=random_beer.origin, 
                alcohol_content=random_beer.alcohol_content, 
                description=random_beer.description, 
                region=random_beer.region
            )
            db.merge(new_daily)
            
            # Record in Done Beers
            done_beer = DoneBeer(
                date=today, 
                name=random_beer.name, 
                alias=random_beer.alias, 
                type=random_beer.type, 
                origin=random_beer.origin, 
                alcohol_content=random_beer.alcohol_content, 
                description=random_beer.description, 
                region=random_beer.region
            )
            db.merge(done_beer)
            
            db.commit()
            print(f"New Beer of the Day selected: {random_beer.name}")
            print(f"Recorded in history.")

    except Exception as e:
        print(f"Error updating Beer of the Day: {e}")
    finally:
        db.close()

# Start the scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(update_beer_of_the_day, CronTrigger(hour=0, minute=0, timezone='UTC'))
scheduler.start()

# Run once on startup if no beer exists for today
@app.on_event("startup")
def startup_event():
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        today = datetime.now(timezone.utc).date()
        daily = db.query(DailyBeer).filter(DailyBeer.date == today).first()
        if not daily:
            print("No beer for today found on startup, selecting one...")
            update_beer_of_the_day()
    finally:
        db.close()
