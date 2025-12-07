from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from models import LaptopDetails, SearchQuery
from services.scraper import get_laptop_details, search_laptops, LAPTOP_DATABASE
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List, Optional
import os

app = FastAPI(title="LaptopSpec Pro API")

app.mount("/static", StaticFiles(directory="static"), name="static")

# API Keys (set via environment variables for security)
API_KEYS = {
    'bestbuy': os.getenv('BESTBUY_API_KEY'),
    'google': os.getenv('GOOGLE_API_KEY')
}


@app.get("/")
def read_root():
    return FileResponse('static/index.html')


@app.get("/suggest")
def suggest_laptops(q: str = ""):
    """Returns matching laptop suggestions from static database."""
    results = search_laptops(q)
    return {"suggestions": results, "source": "database"}


@app.get("/live-suggest")
def live_suggest_laptops(q: str = ""):
    """
    Returns laptop suggestions from BOTH static database AND live web search.
    Results are combined and deduplicated.
    """
    results = []
    
    # 1. First add static database matches (instant)
    db_results = search_laptops(q)
    for r in db_results:
        results.append({
            'name': r['model_name'],
            'key': r['key'],
            'price': r['price'],
            'source': 'database',
            'cached': True
        })
    
    # 2. Add live web search results (if query is specific enough)
    if len(q) >= 4:
        try:
            from services.live_search import live_search
            
            live_results = live_search(q, timeout=4.0)
            
            # Add live results that aren't already in database results
            existing_names = {r['name'].lower() for r in results}
            
            for lr in live_results:
                name_lower = lr['name'].lower()
                if name_lower not in existing_names:
                    results.append({
                        'name': lr['name'],
                        'key': lr['name'].lower(),
                        'price': 'Click to fetch',
                        'source': lr['source'],
                        'url': lr.get('url', ''),
                        'cached': False
                    })
                    existing_names.add(name_lower)
        except Exception as e:
            print(f"Live search error: {e}")
    
    return {"suggestions": results[:12], "source": "hybrid"}


@app.post("/search", response_model=LaptopDetails)
def search_laptop(query: SearchQuery):
    """
    Search for laptop specs.
    Checks: 1) Static DB → 2) Cache → 3) External APIs
    Results are auto-cached for future queries.
    """
    try:
        details = get_laptop_details(query.model_number, API_KEYS)
        return details
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/search/{model_number}", response_model=LaptopDetails)
def search_laptop_get(model_number: str):
    """GET endpoint for laptop search."""
    try:
        details = get_laptop_details(model_number, API_KEYS)
        return details
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/cache/stats")
def get_cache_stats():
    """Get cache statistics."""
    try:
        from services.api_fetcher import get_cache_stats
        stats = get_cache_stats()
        stats['static_database_count'] = len(LAPTOP_DATABASE)
        return stats
    except Exception as e:
        return {"error": str(e), "static_database_count": len(LAPTOP_DATABASE)}


@app.get("/api-status")
def get_api_status():
    """Check which APIs are configured."""
    return {
        "bestbuy": "configured" if API_KEYS.get('bestbuy') else "not configured",
        "google": "configured" if API_KEYS.get('google') else "not configured",
        "duckduckgo": "always available (free)",
        "amazon_autocomplete": "always available (free)",
        "static_database": f"{len(LAPTOP_DATABASE)} laptops"
    }
