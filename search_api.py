from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
import scraper
import logging
import json

# Setup Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SearchAPI")

app = FastAPI(title="Self-Hosted Search API", version="1.0.0")

# Initialize Scraper (Defaulting to False for immediate usability, User needs to enable Tor)
# In production usage, this would be an env var
USE_TOR_DEFAULT = False 
search_engine = scraper.SearchScraper(use_tor=USE_TOR_DEFAULT)

class SearchResult(BaseModel):
    title: str
    link: str
    snippet: str
    source: str

class ScrapeRequest(BaseModel):
    url: str

@app.get("/")
def home():
    return {"message": "Advanced Search Agent API is running. Use /search?q=... to search."}

# Simple File-based Cache
CACHE_FILE = "search_cache.json"

def load_cache():
    try:
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f)

@app.get("/search", response_model=List[SearchResult])
def search(q: str, max_results: int = 10, use_tor: bool = False):
    """
    Search DuckDuckGo via scraping.
    """
    # Standardize query key
    cache_key = f"{q.lower().strip()}_{max_results}"
    cache = load_cache()
    
    if cache_key in cache:
        logger.info(f"Serving '{q}' from cache")
        return cache[cache_key]

    # Re-initialize if the toggle doesn't match current state (simplified logic)
    global search_engine
    # Note: Real implementation would handle session pooling better
    if use_tor:
        search_engine = scraper.SearchScraper(use_tor=True)
    
    results = search_engine.search_duckduckgo(q, max_results)
    
    # Update cache
    if results:
        cache[cache_key] = results
        save_cache(cache)
        
    return results

@app.post("/scrape")
def scrape_url(req: ScrapeRequest):
    """
    Scrape content from a specific URL provided in the JSON body.
    """
    content = search_engine.scrape_page_content(req.url)
    return {"url": req.url, "content_preview": content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
