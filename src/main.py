from fastapi import FastAPI, File, UploadFile, Request, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from json import JSONEncoder
from src.utils.utils import get_db
from src.types.beer import Beer
from src.types.recommendation import RecommendationInput


load_dotenv()
# The connection string format for MySQL:
# mysql+mysqlconnector://<user>:<password>@<host>[:<port>]/<dbname>

origins = [
    "http://localhost",  # Allow local development for front-end
    "http://localhost:8000",  # FastAPI server itself
    "*"
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all headers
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
    # Using ORM to fetch all beers
    beers = db.query(Beer).all()
    
    return {"statusCode": 200, "body": beers}

