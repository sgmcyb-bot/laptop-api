"""
Best Buy API Integration - Free API for laptop specifications
Get your FREE API key at: https://developer.bestbuy.com/

Usage:
1. Sign up at https://developer.bestbuy.com/
2. Get your API key (instant approval)
3. Set environment variable: BESTBUY_API_KEY=your_key_here
   OR pass it directly to functions
"""
import requests
import os
from typing import Optional, Dict, List
from models import LaptopDetails

# Best Buy API endpoint
BESTBUY_API_BASE = "https://api.bestbuy.com/v1"

# USD to INR conversion rate (approximate)
USD_TO_INR = 83

# Laptop category in Best Buy
LAPTOP_CATEGORY = "abcat0502000"


def get_api_key() -> Optional[str]:
    """Get Best Buy API key from environment."""
    return os.getenv('BESTBUY_API_KEY')


def search_bestbuy_laptops(query: str, api_key: str = None, limit: int = 10) -> List[Dict]:
    """
    Search Best Buy for laptops matching the query.
    
    Args:
        query: Search term (e.g., "Dell XPS 15")
        api_key: Best Buy API key (or uses env var)
        limit: Max number of results
    
    Returns:
        List of laptop dicts with specs
    """
    api_key = api_key or get_api_key()
    
    if not api_key:
        print("Best Buy API key not configured")
        return []
    
    try:
        # Search products in laptop category
        url = f"{BESTBUY_API_BASE}/products(search={query}&categoryPath.id={LAPTOP_CATEGORY})"
        
        params = {
            'apiKey': api_key,
            'format': 'json',
            'show': 'sku,name,salePrice,regularPrice,shortDescription,longDescription,manufacturer,modelNumber,url,image,features.feature',
            'pageSize': limit,
            'sort': 'bestSellingRank.asc'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products = data.get('products', [])
            
            results = []
            for p in products:
                # Convert USD to INR
                price_usd = p.get('salePrice') or p.get('regularPrice') or 0
                price_inr = int(price_usd * USD_TO_INR)
                
                # Extract specs from features
                features = p.get('features', {})
                feature_list = features.get('feature', []) if isinstance(features, dict) else []
                
                specs = parse_bestbuy_features(feature_list, p.get('longDescription', ''))
                
                results.append({
                    'sku': p.get('sku'),
                    'name': p.get('name'),
                    'manufacturer': p.get('manufacturer'),
                    'model_number': p.get('modelNumber'),
                    'price_usd': price_usd,
                    'price_inr': f"₹{price_inr:,}",
                    'url': p.get('url'),
                    'image': p.get('image'),
                    'processor': specs.get('processor'),
                    'ram': specs.get('ram'),
                    'storage': specs.get('storage'),
                    'display': specs.get('display'),
                    'graphics': specs.get('graphics'),
                    'os': specs.get('os'),
                })
            
            return results
        else:
            print(f"Best Buy API error: {response.status_code}")
            if response.status_code == 403:
                print("API key may be invalid or expired")
            return []
            
    except Exception as e:
        print(f"Best Buy API exception: {e}")
        return []


def parse_bestbuy_features(features: List[str], description: str = "") -> Dict:
    """Extract specs from Best Buy feature list and description."""
    import re
    
    specs = {}
    text = ' '.join(features) + ' ' + description
    text_lower = text.lower()
    
    # Processor
    proc_patterns = [
        r'(Intel\s+Core\s+(?:Ultra\s+)?\d?\s*i[3579][\-\d\w]*)',
        r'(Intel\s+Core\s+i[3579][\-\d\w]+)',
        r'(AMD\s+Ryzen\s+\d[\-\d\w]*)',
        r'(Apple\s+M[123]\s*(?:Pro|Max)?)',
        r'(\d+th\s+Gen\s+Intel[^,]+)',
    ]
    for pattern in proc_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            specs['processor'] = match.group(1)
            break
    
    # RAM
    ram_match = re.search(r'(\d+)\s*GB\s*(?:DDR[45]|LPDDR[45]|RAM|Memory|system\s+memory)', text, re.IGNORECASE)
    if ram_match:
        specs['ram'] = f"{ram_match.group(1)} GB"
    
    # Storage
    storage_match = re.search(r'(\d+)\s*(GB|TB)\s*(?:SSD|NVMe|PCIe|solid\s+state|storage)', text, re.IGNORECASE)
    if storage_match:
        specs['storage'] = f"{storage_match.group(1)} {storage_match.group(2).upper()} SSD"
    
    # Display
    display_match = re.search(r'(\d+\.?\d*)["\s]*(?:inch|in\.|diagonal|display|screen)', text, re.IGNORECASE)
    if display_match:
        size = display_match.group(1)
        res = ""
        if 'fhd' in text_lower or '1920' in text:
            res = " FHD"
        elif 'qhd' in text_lower or '2560' in text:
            res = " QHD"
        elif '4k' in text_lower or 'uhd' in text_lower:
            res = " 4K UHD"
        specs['display'] = f'{size}"{res}'
    
    # Graphics
    gpu_patterns = [
        r'(NVIDIA\s+GeForce\s+[\w\s]+)',
        r'(AMD\s+Radeon\s+[\w\s]+)',
        r'(Intel\s+(?:Iris\s+Xe|UHD|HD)\s*(?:Graphics)?)',
    ]
    for pattern in gpu_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            specs['graphics'] = match.group(1).strip()
            break
    
    # OS
    if 'windows 11' in text_lower:
        specs['os'] = 'Windows 11'
    elif 'windows 10' in text_lower:
        specs['os'] = 'Windows 10'
    elif 'macos' in text_lower or 'mac os' in text_lower:
        specs['os'] = 'macOS'
    elif 'chrome' in text_lower:
        specs['os'] = 'ChromeOS'
    
    return specs


def get_laptop_from_bestbuy(query: str, api_key: str = None) -> Optional[LaptopDetails]:
    """
    Get laptop details from Best Buy API.
    
    Returns LaptopDetails object or None if not found.
    """
    results = search_bestbuy_laptops(query, api_key, limit=3)
    
    if not results:
        return None
    
    # Use best match (first result)
    r = results[0]
    
    # Get related suggestions from other results
    suggestions = [p['name'][:50] for p in results[1:3]]
    
    return LaptopDetails(
        model_name=r['name'],
        price=r['price_inr'],
        processor=r.get('processor'),
        ram=r.get('ram'),
        storage=r.get('storage'),
        display=r.get('display'),
        graphics=r.get('graphics'),
        os=r.get('os'),
        source_url=r.get('url', ''),
        suggestions=suggestions
    )


def get_popular_laptops(api_key: str = None, limit: int = 20) -> List[Dict]:
    """
    Get popular/best-selling laptops from Best Buy.
    Useful for populating your database.
    """
    api_key = api_key or get_api_key()
    
    if not api_key:
        return []
    
    try:
        url = f"{BESTBUY_API_BASE}/products(categoryPath.id={LAPTOP_CATEGORY})"
        
        params = {
            'apiKey': api_key,
            'format': 'json',
            'show': 'sku,name,salePrice,manufacturer,modelNumber,url',
            'pageSize': limit,
            'sort': 'bestSellingRank.asc'
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            return response.json().get('products', [])
        return []
        
    except Exception as e:
        print(f"Error fetching popular laptops: {e}")
        return []


# Test
if __name__ == "__main__":
    api_key = get_api_key()
    
    if not api_key:
        print("=" * 60)
        print("Best Buy API Key Not Found!")
        print("=" * 60)
        print("\nTo use Best Buy API:")
        print("1. Go to: https://developer.bestbuy.com/")
        print("2. Sign up (free, instant approval)")
        print("3. Get your API key")
        print("4. Set environment variable:")
        print("   Windows: set BESTBUY_API_KEY=your_key_here")
        print("   Linux/Mac: export BESTBUY_API_KEY=your_key_here")
        print("\nOr update main.py to include your key.")
    else:
        print(f"API Key found: {api_key[:8]}...")
        print("\nSearching for 'Dell XPS 15'...")
        results = search_bestbuy_laptops("Dell XPS 15", api_key)
        
        if results:
            print(f"\nFound {len(results)} results:")
            for r in results[:3]:
                print(f"  - {r['name']}")
                print(f"    Price: {r['price_inr']}")
                print(f"    Processor: {r.get('processor', 'N/A')}")
        else:
            print("No results found")
