from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from reddit_client import search_reddit
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="Reddit Evidence Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Reddit Evidence Analyzer API"}

@app.get("/reddit/search")
def search_reddit_posts(query: str = Query(..., min_length=1)):
    try:
        results = search_reddit(query)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
