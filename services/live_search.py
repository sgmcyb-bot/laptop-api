"""
Live Search API - Fetches laptop suggestions from multiple external sources
"""
import requests
import re
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/json,*/*',
    'Accept-Language': 'en-US,en;q=0.9',
}

# Rate limiting
last_request_times = {}


def rate_limit(source: str, min_interval: float = 1.0):
    """Simple rate limiter."""
    now = time.time()
    if source in last_request_times:
        elapsed = now - last_request_times[source]
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
    last_request_times[source] = time.time()


def search_duckduckgo(query: str) -> List[Dict]:
    """
    Search DuckDuckGo for laptop models.
    Returns list of {name, url, source} dicts.
    """
    results = []
    
    try:
        rate_limit('duckduckgo', 1.0)
        
        # DuckDuckGo HTML search (no API key needed)
        url = f"https://html.duckduckgo.com/html/?q={query}+laptop+specifications"
        
        response = requests.get(url, headers=HEADERS, timeout=8)
        
        if response.status_code == 200:
            # Parse results from HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find result links
            for result in soup.find_all('a', class_='result__a')[:8]:
                title = result.get_text(strip=True)
                href = result.get('href', '')
                
                # Extract actual URL from DDG redirect
                if 'uddg=' in href:
                    import urllib.parse
                    parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                    if 'uddg' in parsed:
                        href = parsed['uddg'][0]
                
                # Filter for laptop-related results
                title_lower = title.lower()
                if any(kw in title_lower for kw in ['laptop', 'notebook', 'specifications', 'specs', 'review']):
                    # Clean up the title to extract model name
                    model_name = clean_model_name(title)
                    if model_name:
                        results.append({
                            'name': model_name,
                            'url': href,
                            'source': 'web'
                        })
        
    except Exception as e:
        print(f"DuckDuckGo search error: {e}")
    
    return results


def search_amazon_autocomplete(query: str) -> List[Dict]:
    """
    Use Amazon's autocomplete API for laptop suggestions.
    Free, no key required.
    """
    results = []
    
    try:
        rate_limit('amazon', 0.5)
        
        # Amazon India autocomplete
        url = f"https://completion.amazon.in/api/2017/suggestions?mid=A21TJRUUN4KGV&alias=aps&fresh=0&ks=80&prefix={query}&event=onKeyPress&limit=10&fb=1&suggestion-type=KEYWORD"
        
        response = requests.get(url, headers=HEADERS, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            suggestions = data.get('suggestions', [])
            
            for s in suggestions:
                value = s.get('value', '')
                if value and 'laptop' in value.lower():
                    results.append({
                        'name': value.title(),
                        'url': f"https://www.amazon.in/s?k={value.replace(' ', '+')}",
                        'source': 'amazon'
                    })
        
    except Exception as e:
        print(f"Amazon autocomplete error: {e}")
    
    return results


def search_flipkart_autocomplete(query: str) -> List[Dict]:
    """
    Use Flipkart's autocomplete for Indian laptop suggestions.
    """
    results = []
    
    try:
        rate_limit('flipkart', 0.5)
        
        url = f"https://www.flipkart.com/napi/amc/autosuggest?q={query}"
        
        response = requests.get(url, headers=HEADERS, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            suggestions = data.get('suggestions', [])
            
            for s in suggestions:
                title = s.get('title', '') or s.get('name', '')
                if title and 'laptop' in title.lower():
                    results.append({
                        'name': title,
                        'url': f"https://www.flipkart.com/search?q={title.replace(' ', '+')}",
                        'source': 'flipkart'
                    })
        
    except Exception as e:
        print(f"Flipkart autocomplete error: {e}")
    
    return results


def clean_model_name(title: str) -> Optional[str]:
    """
    Extract clean laptop model name from search result title.
    """
    # Remove common suffixes
    remove_patterns = [
        r'\s*-\s*specifications.*$',
        r'\s*-\s*specs.*$', 
        r'\s*-\s*review.*$',
        r'\s*\|.*$',
        r'\s*:\s*price.*$',
        r'\s*price in india.*$',
        r'\s*buy online.*$',
        r'\s*full specification.*$',
    ]
    
    cleaned = title
    for pattern in remove_patterns:
        cleaned = re.sub(pattern, '', cleaned, flags=re.IGNORECASE)
    
    cleaned = cleaned.strip()
    
    # Must have at least some meaningful content
    if len(cleaned) < 5:
        return None
    
    # Limit length
    if len(cleaned) > 80:
        cleaned = cleaned[:80]
    
    return cleaned


def live_search(query: str, timeout: float = 5.0) -> List[Dict]:
    """
    Main function: Search multiple sources in parallel for laptop suggestions.
    Returns deduplicated list of suggestions.
    """
    if not query or len(query) < 3:
        return []
    
    all_results = []
    
    # Run searches in parallel
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            executor.submit(search_duckduckgo, query): 'duckduckgo',
            executor.submit(search_amazon_autocomplete, query): 'amazon',
            # executor.submit(search_flipkart_autocomplete, query): 'flipkart',
        }
        
        for future in as_completed(futures, timeout=timeout):
            source = futures[future]
            try:
                results = future.result()
                all_results.extend(results)
            except Exception as e:
                print(f"Search {source} failed: {e}")
    
    # Deduplicate by normalized name
    seen = set()
    unique_results = []
    
    for r in all_results:
        name_key = r['name'].lower().strip()
        if name_key not in seen and len(name_key) > 5:
            seen.add(name_key)
            unique_results.append(r)
    
    return unique_results[:10]


# Test
if __name__ == "__main__":
    print("Testing live search...")
    results = live_search("Dell Latitude 5440")
    print(f"Found {len(results)} results:")
    for r in results:
        print(f"  - {r['name']} ({r['source']})")
