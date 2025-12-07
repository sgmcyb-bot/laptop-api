"""
Dell Laptop Scraper - Fetches specs from Dell India website
"""
import requests
from bs4 import BeautifulSoup
import re
import json
from typing import Optional, Dict, List
from models import LaptopDetails

# Dell India API endpoints (discovered from their website)
DELL_SEARCH_URL = "https://www.dell.com/csbapi/en-in/search/products"
DELL_PRODUCT_URL = "https://www.dell.com/en-in/shop/productdetailsreview"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/html, */*',
    'Accept-Language': 'en-IN,en;q=0.9',
    'Referer': 'https://www.dell.com/en-in',
}


def search_dell_laptops(query: str) -> List[Dict]:
    """
    Search Dell India for laptops matching the query.
    Returns list of products with basic info.
    """
    try:
        # Dell's search API
        search_url = f"https://www.dell.com/csbapi/en-in/search/products?q={query}&limit=10&offset=0"
        
        response = requests.get(search_url, headers=HEADERS, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            products = []
            
            for item in data.get('products', []):
                products.append({
                    'name': item.get('title', ''),
                    'price': item.get('price', {}).get('value', ''),
                    'url': item.get('url', ''),
                    'sku': item.get('sku', '')
                })
            
            return products
        else:
            print(f"Dell search failed: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"Dell search error: {e}")
        return []


def scrape_dell_product_page(url: str) -> Optional[Dict]:
    """
    Scrape a Dell product page for specifications.
    """
    try:
        # Ensure full URL
        if not url.startswith('http'):
            url = f"https://www.dell.com{url}"
        
        response = requests.get(url, headers=HEADERS, timeout=15)
        
        if response.status_code != 200:
            print(f"Failed to fetch Dell page: {response.status_code}")
            return None
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        specs = {}
        
        # Try to find product name
        title_elem = soup.find('h1', class_=re.compile(r'product.*title|page.*title', re.I))
        if title_elem:
            specs['model_name'] = title_elem.get_text(strip=True)
        
        # Try to find price
        price_elem = soup.find(class_=re.compile(r'price|dell-price', re.I))
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            # Extract numeric price
            price_match = re.search(r'₹?\s*([\d,]+)', price_text)
            if price_match:
                specs['price'] = f"₹{price_match.group(1)}"
        
        # Try to find specifications table
        spec_tables = soup.find_all('table')
        for table in spec_tables:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['th', 'td'])
                if len(cells) >= 2:
                    key = cells[0].get_text(strip=True).lower()
                    value = cells[1].get_text(strip=True)
                    
                    if 'processor' in key or 'cpu' in key:
                        specs['processor'] = value
                    elif 'memory' in key or 'ram' in key:
                        specs['ram'] = value
                    elif 'storage' in key or 'hard' in key or 'ssd' in key:
                        specs['storage'] = value
                    elif 'display' in key or 'screen' in key:
                        specs['display'] = value
                    elif 'graphic' in key or 'gpu' in key:
                        specs['graphics'] = value
                    elif 'operating' in key or 'os' in key:
                        specs['os'] = value
        
        # Also try to extract from structured data (JSON-LD)
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict):
                    if 'name' in data and 'model_name' not in specs:
                        specs['model_name'] = data['name']
                    if 'offers' in data and 'price' not in specs:
                        offers = data['offers']
                        if isinstance(offers, dict) and 'price' in offers:
                            specs['price'] = f"₹{offers['price']}"
            except:
                continue
        
        # Try to extract from product overview sections
        overview_divs = soup.find_all('div', class_=re.compile(r'spec|feature|overview', re.I))
        for div in overview_divs:
            text = div.get_text(separator=' ', strip=True)
            
            # Look for patterns
            if 'processor' not in specs:
                proc_match = re.search(r'(Intel[^,]+|AMD[^,]+)', text, re.I)
                if proc_match:
                    specs['processor'] = proc_match.group(1)
            
            if 'ram' not in specs:
                ram_match = re.search(r'(\d+\s*GB)\s*(DDR\d*|RAM|Memory)', text, re.I)
                if ram_match:
                    specs['ram'] = ram_match.group(0)
            
            if 'storage' not in specs:
                storage_match = re.search(r'(\d+\s*(?:GB|TB))\s*(?:SSD|HDD|Storage)', text, re.I)
                if storage_match:
                    specs['storage'] = storage_match.group(0)
        
        return specs if specs else None
        
    except Exception as e:
        print(f"Dell page scrape error: {e}")
        return None


def get_dell_laptop_details(model_query: str) -> Optional[LaptopDetails]:
    """
    Main function to get Dell laptop details by searching and scraping.
    """
    print(f"Searching Dell India for: {model_query}")
    
    # Search for the model
    products = search_dell_laptops(model_query)
    
    if not products:
        print("No Dell products found via search API")
        return None
    
    # Try to scrape the first matching product
    for product in products[:3]:  # Try first 3 results
        if product.get('url'):
            print(f"Scraping: {product['name']}")
            specs = scrape_dell_product_page(product['url'])
            
            if specs:
                return LaptopDetails(
                    model_name=specs.get('model_name', product.get('name', model_query)),
                    price=specs.get('price', product.get('price', 'Contact Dell')),
                    processor=specs.get('processor'),
                    ram=specs.get('ram'),
                    storage=specs.get('storage'),
                    display=specs.get('display'),
                    graphics=specs.get('graphics'),
                    os=specs.get('os', 'Windows 11'),
                    source_url=product['url'] if product['url'].startswith('http') else f"https://www.dell.com{product['url']}",
                    suggestions=[]
                )
    
    return None


# Test function
if __name__ == "__main__":
    result = get_dell_laptop_details("Latitude 3410")
    if result:
        print(f"\nFound: {result.model_name}")
        print(f"Price: {result.price}")
        print(f"Processor: {result.processor}")
        print(f"RAM: {result.ram}")
        print(f"Storage: {result.storage}")
    else:
        print("No results found")
