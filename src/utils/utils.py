from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("db")
SQLALCHEMY_DATABASE_PORT = os.getenv("port")
SQLALCHEMY_DATABASE_USER = os.getenv("usn")
SQLALCHEMY_DATABASE_PASSWORD = os.getenv("pwd")
SQLALCHEMY_DATABASE_NAME = os.getenv("dbname", "beerdle")

connection_string = f"mysql+mysqlconnector://{SQLALCHEMY_DATABASE_USER}:{SQLALCHEMY_DATABASE_PASSWORD}@{SQLALCHEMY_DATABASE_URL}:{SQLALCHEMY_DATABASE_PORT}/{SQLALCHEMY_DATABASE_NAME}"

engine = create_engine(connection_string)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()