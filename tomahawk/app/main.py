from fastapi import FastAPI, Request
from app.routers import scoring
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

app = FastAPI()

app.include_router(scoring.router, tags=["Comment Scoring"])