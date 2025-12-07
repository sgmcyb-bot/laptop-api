"""
CSV Data Loader - Loads laptop data from CSV file
"""
import csv
import os
from models import LaptopDetails
from typing import Dict

CSV_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'laptops.csv')


def load_laptops_from_csv() -> Dict[str, LaptopDetails]:
    """Load all laptops from CSV file into a dictionary."""
    laptops = {}
    
    try:
        with open(CSV_PATH, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                key = row['model_key'].lower().strip()
                
                # Parse suggestions (comma-separated in quotes)
                suggestions = []
                if row.get('suggestions'):
                    suggestions = [s.strip() for s in row['suggestions'].split(',')]
                
                laptops[key] = LaptopDetails(
                    model_name=row.get('model_name', ''),
                    price=row.get('price', ''),
                    processor=row.get('processor', ''),
                    ram=row.get('ram', ''),
                    storage=row.get('storage', ''),
                    display=row.get('display', ''),
                    graphics=row.get('graphics', ''),
                    os=row.get('os', ''),
                    source_url=f"https://www.google.com/search?q={row['model_name'].replace(' ', '+')}+specifications",
                    suggestions=suggestions
                )
        
        print(f"Loaded {len(laptops)} laptops from CSV")
        
    except Exception as e:
        print(f"CSV load error: {e}")
    
    return laptops


# Load on import
CSV_LAPTOPS = load_laptops_from_csv()


if __name__ == "__main__":
    print(f"Total laptops loaded: {len(CSV_LAPTOPS)}")
    print("\nSample entries:")
    for key in list(CSV_LAPTOPS.keys())[:5]:
        print(f"  - {key}: {CSV_LAPTOPS[key].model_name}")
