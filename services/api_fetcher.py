"""
Multi-Source API Service with Smart Caching + Web Scraping
Fetches laptop data from multiple sources, caches in SQLite database
"""
import requests
from bs4 import BeautifulSoup
import json
import time
import re
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import sqlite3
import os

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'laptop_cache.db')


def init_cache_db():
    """Initialize the SQLite cache database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS laptop_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_key TEXT UNIQUE,
            model_name TEXT,
            price TEXT,
            processor TEXT,
            ram TEXT,
            storage TEXT,
            display TEXT,
            graphics TEXT,
            os TEXT,
            source_url TEXT,
            source_api TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def get_from_cache(search_key: str) -> Optional[Dict]:
    """Check if laptop data exists in cache and is not expired."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT model_name, price, processor, ram, storage, display, 
                   graphics, os, source_url, source_api
            FROM laptop_cache 
            WHERE search_key = ? AND (expires_at IS NULL OR expires_at > datetime('now'))
        ''', (search_key.lower(),))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'model_name': row[0],
                'price': row[1],
                'processor': row[2],
                'ram': row[3],
                'storage': row[4],
                'display': row[5],
                'graphics': row[6],
                'os': row[7],
                'source_url': row[8],
                'source_api': row[9],
                'from_cache': True
            }
        return None
        
    except Exception as e:
        print(f"Cache read error: {e}")
        return None


def save_to_cache(search_key: str, data: Dict, source_api: str, cache_days: int = 30):
    """Save laptop data to cache with expiration."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        expires_at = datetime.now() + timedelta(days=cache_days)
        
        cursor.execute('''
            INSERT OR REPLACE INTO laptop_cache 
            (search_key, model_name, price, processor, ram, storage, display, 
             graphics, os, source_url, source_api, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            search_key.lower(),
            data.get('model_name'),
            data.get('price'),
            data.get('processor'),
            data.get('ram'),
            data.get('storage'),
            data.get('display'),
            data.get('graphics'),
            data.get('os'),
            data.get('source_url'),
            source_api,
            expires_at
        ))
        
        conn.commit()
        conn.close()
        print(f"Cached: {search_key} from {source_api}")
        return True
        
    except Exception as e:
        print(f"Cache write error: {e}")
        return False


def scrape_product_page(url: str, model_name: str) -> Optional[Dict]:
    """
    Scrape a product page for laptop specifications.
    Works with Amazon, Flipkart, and generic pages.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        
        if response.status_code != 200:
            print(f"Page fetch failed: {response.status_code}")
            return None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        text = soup.get_text(separator=' ', strip=True).lower()
        
        specs = {
            'model_name': model_name,
            'source_url': url
        }
        
        # Extract price (Indian Rupees)
        price_patterns = [
            r'₹\s*([\d,]+)',
            r'rs\.?\s*([\d,]+)',
            r'inr\s*([\d,]+)',
            r'price[:\s]*([\d,]+)'
        ]
        for pattern in price_patterns:
            match = re.search(pattern, text)
            if match:
                price_num = match.group(1).replace(',', '')
                if len(price_num) >= 4:  # At least ₹1000
                    specs['price'] = f"₹{match.group(1)}"
                    break
        
        # Extract processor
        proc_patterns = [
            r'(intel\s+core\s+(?:ultra\s+)?\d?\s*i[3579][\-\d\w]*)',
            r'(intel\s+core\s+i[3579][\-\d\w]+)',
            r'(amd\s+ryzen\s+\d[\-\d\w]*)',
            r'(apple\s+m[123]\s*(?:pro|max)?)',
            r'(\d+th\s+gen\s+intel[^,]+)',
            r'(intel\s+celeron[^,]*)',
            r'(intel\s+pentium[^,]*)'
        ]
        for pattern in proc_patterns:
            match = re.search(pattern, text)
            if match:
                specs['processor'] = match.group(1).title()
                break
        
        # Extract RAM
        ram_patterns = [
            r'(\d+)\s*gb\s*(?:ddr[45]|lpddr[45]|ram|memory)',
            r'ram[:\s]*(\d+)\s*gb',
            r'memory[:\s]*(\d+)\s*gb'
        ]
        for pattern in ram_patterns:
            match = re.search(pattern, text)
            if match:
                specs['ram'] = f"{match.group(1)} GB"
                break
        
        # Extract storage
        storage_patterns = [
            r'(\d+)\s*(gb|tb)\s*(?:ssd|nvme|pcie)',
            r'ssd[:\s]*(\d+)\s*(gb|tb)',
            r'storage[:\s]*(\d+)\s*(gb|tb)',
            r'(\d+)\s*(gb|tb)\s*(?:hard|hdd)'
        ]
        for pattern in storage_patterns:
            match = re.search(pattern, text)
            if match:
                size = match.group(1)
                unit = match.group(2).upper()
                specs['storage'] = f"{size} {unit} SSD"
                break
        
        # Extract display
        display_patterns = [
            r'(\d+\.?\d*)\s*(?:inch|")\s*(?:fhd|full\s*hd|hd|wuxga|qhd|uhd|4k)?',
            r'display[:\s]*(\d+\.?\d*)\s*(?:inch|")',
            r'screen[:\s]*(\d+\.?\d*)\s*(?:inch|")'
        ]
        for pattern in display_patterns:
            match = re.search(pattern, text)
            if match:
                size = match.group(1)
                if 10 < float(size) < 20:  # Valid laptop screen size
                    specs['display'] = f'{size}" Display'
                    break
        
        # Extract graphics
        graphics_patterns = [
            r'(nvidia\s+geforce\s+[\w\s]+)',
            r'(amd\s+radeon\s+[\w\s]+)',
            r'(intel\s+(?:iris\s+xe|uhd|hd)\s*(?:graphics)?)',
            r'(integrated\s+graphics)'
        ]
        for pattern in graphics_patterns:
            match = re.search(pattern, text)
            if match:
                specs['graphics'] = match.group(1).title()
                break
        
        # Default OS
        if 'windows 11' in text:
            specs['os'] = 'Windows 11'
        elif 'windows 10' in text:
            specs['os'] = 'Windows 10'
        elif 'macos' in text or 'mac os' in text:
            specs['os'] = 'macOS'
        
        # Check if we got at least some useful specs
        if specs.get('processor') or specs.get('ram') or specs.get('price'):
            return specs
        
        return None
        
    except Exception as e:
        print(f"Scrape error: {e}")
        return None


def search_and_scrape(query: str) -> Optional[Dict]:
    """
    Search for the laptop via DuckDuckGo and scrape the first relevant result.
    """
    try:
        # Search DuckDuckGo HTML
        search_url = f"https://html.duckduckgo.com/html/?q={query}+laptop+specifications+price"
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find result links
        for result in soup.find_all('a', class_='result__a')[:5]:
            title = result.get_text(strip=True)
            href = result.get('href', '')
            
            # Extract actual URL from DDG redirect
            if 'uddg=' in href:
                import urllib.parse
                parsed = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                if 'uddg' in parsed:
                    href = parsed['uddg'][0]
            
            # Skip non-laptop results
            title_lower = title.lower()
            if not any(kw in title_lower for kw in ['laptop', 'notebook', 'specifications', 'specs']):
                continue
            
            # Skip blocked sites
            if any(blocked in href for blocked in ['zhihu', 'baidu', '.cn/', 'driver', 'support']):
                continue
            
            print(f"Trying to scrape: {href}")
            specs = scrape_product_page(href, query)
            
            if specs:
                return specs
        
        return None
        
    except Exception as e:
        print(f"Search error: {e}")
        return None


def fetch_laptop_from_apis(query: str, api_keys: Dict = None) -> Optional[Dict]:
    """
    Main function: Fetch laptop data from cache or web scraping.
    """
    if api_keys is None:
        api_keys = {}
    
    # Initialize database
    init_cache_db()
    
    # 1. Check cache first
    cached = get_from_cache(query)
    if cached:
        print(f"Cache HIT: {query}")
        return cached
    
    print(f"Cache MISS: {query} - Searching web...")
    
    # 2. Search and scrape
    result = search_and_scrape(query)
    
    if result:
        save_to_cache(query, result, 'web_scrape')
        return result
    
    print(f"No results for: {query}")
    return None


def get_cache_stats() -> Dict:
    """Get statistics about the cache."""
    try:
        init_cache_db()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM laptop_cache')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM laptop_cache WHERE expires_at > datetime("now")')
        valid = cursor.fetchone()[0]
        
        cursor.execute('SELECT source_api, COUNT(*) FROM laptop_cache GROUP BY source_api')
        by_source = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'total_cached': total,
            'valid_entries': valid,
            'by_source': by_source
        }
    except:
        return {'total_cached': 0, 'valid_entries': 0, 'by_source': {}}


# Test
if __name__ == "__main__":
    print("Testing API fetcher...")
    result = fetch_laptop_from_apis("Dell Latitude 7350")
    if result:
        print(f"\nSuccess!")
        for k, v in result.items():
            print(f"  {k}: {v}")
    else:
        print("No results")
