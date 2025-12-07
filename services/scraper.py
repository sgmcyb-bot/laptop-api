"""
Laptop Specs Service - Comprehensive Database with Search/Suggest
"""
from models import LaptopDetails
from typing import Optional, List
import re

# Import CSV data
try:
    from services.csv_loader import CSV_LAPTOPS
except ImportError:
    CSV_LAPTOPS = {}

# ============================================================================
# STATIC DATABASE - Popular Laptops
# ============================================================================

LAPTOP_DATABASE = {
    # Dell XPS Series
    "dell xps 15": LaptopDetails(
        model_name="Dell XPS 15 (9530)",
        price="₹124,417",
        processor="13th Gen Intel Core i7-13700H",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" 3.5K OLED",
        graphics="NVIDIA GeForce RTX 4050",
        os="Windows 11 Home",
        source_url="https://www.dell.com/xps-15",
        suggestions=["Dell XPS 13", "Dell XPS 17"]
    ),
    "dell xps 13": LaptopDetails(
        model_name="Dell XPS 13 (9315)",
        price="₹82,917",
        processor="12th Gen Intel Core i7-1250U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="13.4\" FHD+",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.dell.com/xps-13",
        suggestions=["Dell XPS 15", "Dell XPS 17"]
    ),
    
    # Dell Latitude Series (Business laptops)
    "dell latitude 3410": LaptopDetails(
        model_name="Dell Latitude 3410",
        price="₹62,167",
        processor="10th Gen Intel Core i5-10210U",
        ram="8 GB DDR4",
        storage="256 GB SSD",
        display="14\" FHD (1920x1080)",
        graphics="Intel UHD Graphics",
        os="Windows 10 Pro",
        source_url="https://www.dell.com/latitude-3410",
        suggestions=["Dell Latitude 3420", "Dell Latitude 5410"]
    ),
    "dell latitude 3420": LaptopDetails(
        model_name="Dell Latitude 3420",
        price="₹70,467",
        processor="11th Gen Intel Core i5-1135G7",
        ram="8 GB DDR4",
        storage="256 GB SSD",
        display="14\" FHD (1920x1080)",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-3420",
        suggestions=["Dell Latitude 3410", "Dell Latitude 3520"]
    ),
    "dell latitude 3520": LaptopDetails(
        model_name="Dell Latitude 3520",
        price="₹74,617",
        processor="11th Gen Intel Core i5-1145G7",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-3520",
        suggestions=["Dell Latitude 3420", "Dell Latitude 5520"]
    ),
    "dell latitude 5410": LaptopDetails(
        model_name="Dell Latitude 5410",
        price="₹82,917",
        processor="10th Gen Intel Core i7-10610U",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="14\" FHD",
        graphics="Intel UHD Graphics",
        os="Windows 10 Pro",
        source_url="https://www.dell.com/latitude-5410",
        suggestions=["Dell Latitude 5420", "Dell Latitude 5510"]
    ),
    "dell latitude 5420": LaptopDetails(
        model_name="Dell Latitude 5420",
        price="₹95,367",
        processor="11th Gen Intel Core i7-1185G7",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="14\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5420",
        suggestions=["Dell Latitude 5430", "Dell Latitude 5520"]
    ),
    "dell latitude 5430": LaptopDetails(
        model_name="Dell Latitude 5430",
        price="₹1,08,000",
        processor="12th Gen Intel Core i5-1245U",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="14\" FHD (1920x1080)",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5430",
        suggestions=["Dell Latitude 5440", "Dell Latitude 5530"]
    ),
    "dell latitude 5440": LaptopDetails(
        model_name="Dell Latitude 5440",
        price="₹1,15,000",
        processor="13th Gen Intel Core i5-1345U",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD (1920x1080) IPS",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5440",
        suggestions=["Dell Latitude 5540", "Dell Latitude 5450"]
    ),
    "dell latitude 5450": LaptopDetails(
        model_name="Dell Latitude 5450",
        price="₹1,25,000",
        processor="Intel Core Ultra 5 125U",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD (1920x1080) IPS",
        graphics="Intel Graphics",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5450",
        suggestions=["Dell Latitude 5440", "Dell Latitude 7450"]
    ),
    "dell latitude 5520": LaptopDetails(
        model_name="Dell Latitude 5520",
        price="₹99,517",
        processor="11th Gen Intel Core i7-1185G7",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5520",
        suggestions=["Dell Latitude 5530", "Dell Latitude 7520"]
    ),
    "dell latitude 5530": LaptopDetails(
        model_name="Dell Latitude 5530",
        price="₹1,12,000",
        processor="12th Gen Intel Core i5-1245U",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5530",
        suggestions=["Dell Latitude 5540", "Dell Latitude 5440"]
    ),
    "dell latitude 5540": LaptopDetails(
        model_name="Dell Latitude 5540",
        price="₹1,18,000",
        processor="13th Gen Intel Core i5-1345U",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD IPS",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-5540",
        suggestions=["Dell Latitude 5440", "Dell Latitude 5550"]
    ),
    
    # Dell Latitude 7000 Series (Premium Business)
    "dell latitude 7330": LaptopDetails(
        model_name="Dell Latitude 7330",
        price="₹1,35,000",
        processor="12th Gen Intel Core i7-1265U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="13.3\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7330",
        suggestions=["Dell Latitude 7340", "Dell Latitude 7430"]
    ),
    "dell latitude 7340": LaptopDetails(
        model_name="Dell Latitude 7340",
        price="₹1,42,000",
        processor="13th Gen Intel Core i7-1365U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="13.3\" FHD Touch",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7340",
        suggestions=["Dell Latitude 7350", "Dell Latitude 7440"]
    ),
    "dell latitude 7350": LaptopDetails(
        model_name="Dell Latitude 7350",
        price="₹1,55,000",
        processor="Intel Core Ultra 7 165U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="13.3\" FHD+ Touch",
        graphics="Intel Graphics",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7350",
        suggestions=["Dell Latitude 7450", "Dell Latitude 9350"]
    ),
    "dell latitude 7420": LaptopDetails(
        model_name="Dell Latitude 7420",
        price="₹1,24,417",
        processor="11th Gen Intel Core i7-1185G7 vPro",
        ram="16 GB LPDDR4",
        storage="512 GB SSD",
        display="14\" FHD Touch",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7420",
        suggestions=["Dell Latitude 7430", "Dell Latitude 7520"]
    ),
    "dell latitude 7430": LaptopDetails(
        model_name="Dell Latitude 7430",
        price="₹1,38,000",
        processor="12th Gen Intel Core i7-1265U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7430",
        suggestions=["Dell Latitude 7440", "Dell Latitude 7530"]
    ),
    "dell latitude 7440": LaptopDetails(
        model_name="Dell Latitude 7440",
        price="₹1,48,000",
        processor="13th Gen Intel Core i7-1365U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" 2.5K QHD+",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7440",
        suggestions=["Dell Latitude 7450", "Dell Latitude 7540"]
    ),
    "dell latitude 7450": LaptopDetails(
        model_name="Dell Latitude 7450",
        price="₹1,62,000",
        processor="Intel Core Ultra 7 165U",
        ram="32 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" QHD+ Touch",
        graphics="Intel Graphics",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7450",
        suggestions=["Dell Latitude 7350", "Dell Latitude 9450"]
    ),
    "dell latitude 7520": LaptopDetails(
        model_name="Dell Latitude 7520",
        price="₹1,32,717",
        processor="11th Gen Intel Core i7-1185G7 vPro",
        ram="16 GB LPDDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-7520",
        suggestions=["Dell Latitude 7530", "Dell Latitude 7420"]
    ),
    "dell latitude 9420": LaptopDetails(
        model_name="Dell Latitude 9420 2-in-1",
        price="₹165,917",
        processor="11th Gen Intel Core i7-1185G7 vPro",
        ram="16 GB LPDDR4",
        storage="512 GB SSD",
        display="14\" QHD+ Touch",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/latitude-9420",
        suggestions=["Dell Latitude 9520", "Dell XPS 13"]
    ),
    
    # Dell Precision Series (Workstations)
    "dell precision 3470": LaptopDetails(
        model_name="Dell Precision 3470",
        price="₹107,817",
        processor="12th Gen Intel Core i7-1270P",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/precision-3470",
        suggestions=["Dell Precision 3570", "Dell Precision 5470"]
    ),
    "dell precision 3570": LaptopDetails(
        model_name="Dell Precision 3570",
        price="₹120,267",
        processor="12th Gen Intel Core i7-1280P",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="NVIDIA T550",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/precision-3570",
        suggestions=["Dell Precision 3470", "Dell Precision 5570"]
    ),
    "dell precision 5470": LaptopDetails(
        model_name="Dell Precision 5470",
        price="₹149,317",
        processor="12th Gen Intel Core i7-12800H",
        ram="32 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD+",
        graphics="NVIDIA RTX A1000",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/precision-5470",
        suggestions=["Dell Precision 5570", "Dell Precision 7470"]
    ),
    "dell precision 5570": LaptopDetails(
        model_name="Dell Precision 5570",
        price="₹182,517",
        processor="12th Gen Intel Core i7-12800H",
        ram="32 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" 3.5K OLED",
        graphics="NVIDIA RTX A2000",
        os="Windows 11 Pro",
        source_url="https://www.dell.com/precision-5570",
        suggestions=["Dell Precision 5470", "Dell XPS 15"]
    ),
    
    # Dell Inspiron Series
    "dell inspiron 14": LaptopDetails(
        model_name="Dell Inspiron 14 5430",
        price="₹58,017",
        processor="13th Gen Intel Core i5-1335U",
        ram="8 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD+",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.dell.com/inspiron-14",
        suggestions=["Dell Inspiron 15", "Dell Inspiron 16"]
    ),
    "dell inspiron 15": LaptopDetails(
        model_name="Dell Inspiron 15 3520",
        price="₹45,567",
        processor="Intel Core i5-1235U",
        ram="8 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel UHD",
        os="Windows 11 Home",
        source_url="https://www.dell.com/inspiron-15",
        suggestions=["Dell Inspiron 14", "Dell XPS 15"]
    ),
    "dell inspiron 16": LaptopDetails(
        model_name="Dell Inspiron 16 5630",
        price="₹70,467",
        processor="13th Gen Intel Core i7-1360P",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="16\" FHD+",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.dell.com/inspiron-16",
        suggestions=["Dell Inspiron 15", "Dell XPS 15"]
    ),
    
    # Dell G Series (Gaming)
    "dell g15": LaptopDetails(
        model_name="Dell G15 5530 Gaming",
        price="₹82,917",
        processor="Intel Core i7-13650HX",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD 165Hz",
        graphics="NVIDIA GeForce RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.dell.com/g15",
        suggestions=["Dell G16", "Alienware m15"]
    ),
    "dell g16": LaptopDetails(
        model_name="Dell G16 7630 Gaming",
        price="₹107,817",
        processor="Intel Core i7-13700HX",
        ram="16 GB DDR5",
        storage="1 TB SSD",
        display="16\" QHD+ 240Hz",
        graphics="NVIDIA GeForce RTX 4070",
        os="Windows 11 Home",
        source_url="https://www.dell.com/g16",
        suggestions=["Dell G15", "Alienware m16"]
    ),
    
    # Apple MacBooks
    "macbook air m1": LaptopDetails(
        model_name="MacBook Air (M1, 2020)",
        price="₹82,917",
        processor="Apple M1 (8-core)",
        ram="8 GB unified",
        storage="256 GB SSD",
        display="13.3\" Retina",
        graphics="7-core GPU",
        os="macOS Sonoma",
        source_url="https://www.apple.com/macbook-air",
        suggestions=["MacBook Air M2", "MacBook Pro 14"]
    ),
    "macbook air m2": LaptopDetails(
        model_name="MacBook Air (M2, 2022)",
        price="₹91,217",
        processor="Apple M2 (8-core)",
        ram="8 GB unified",
        storage="512 GB SSD",
        display="13.6\" Liquid Retina",
        graphics="10-core GPU",
        os="macOS Sonoma",
        source_url="https://www.apple.com/macbook-air-m2",
        suggestions=["MacBook Air M3", "MacBook Pro 14"]
    ),
    "macbook air m3": LaptopDetails(
        model_name="MacBook Air (M3, 2024)",
        price="₹91,217",
        processor="Apple M3 (8-core)",
        ram="8 GB unified",
        storage="256 GB SSD",
        display="13.6\" Liquid Retina",
        graphics="10-core GPU",
        os="macOS Sonoma",
        source_url="https://www.apple.com/macbook-air-m3",
        suggestions=["MacBook Air M2", "MacBook Pro 14"]
    ),
    "macbook pro 14": LaptopDetails(
        model_name="MacBook Pro 14\" (M3 Pro)",
        price="₹165,917",
        processor="Apple M3 Pro (12-core)",
        ram="18 GB unified",
        storage="512 GB SSD",
        display="14.2\" Liquid Retina XDR",
        graphics="18-core GPU",
        os="macOS Sonoma",
        source_url="https://www.apple.com/macbook-pro-14",
        suggestions=["MacBook Pro 16", "MacBook Air M3"]
    ),
    "macbook pro 16": LaptopDetails(
        model_name="MacBook Pro 16\" (M3 Max)",
        price="₹290,417",
        processor="Apple M3 Max (16-core)",
        ram="48 GB unified",
        storage="1 TB SSD",
        display="16.2\" Liquid Retina XDR",
        graphics="40-core GPU",
        os="macOS Sonoma",
        source_url="https://www.apple.com/macbook-pro-16",
        suggestions=["MacBook Pro 14", "Mac Studio"]
    ),
    
    # HP Series
    "hp spectre x360": LaptopDetails(
        model_name="HP Spectre x360 14",
        price="₹103,667",
        processor="Intel Core Ultra 7 155H",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" 2.8K OLED Touch",
        graphics="Intel Arc",
        os="Windows 11 Home",
        source_url="https://www.hp.com/spectre",
        suggestions=["HP Envy x360", "HP EliteBook"]
    ),
    "hp envy x360": LaptopDetails(
        model_name="HP ENVY x360 15",
        price="₹74,617",
        processor="AMD Ryzen 7 7730U",
        ram="16 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD Touch",
        graphics="AMD Radeon",
        os="Windows 11 Home",
        source_url="https://www.hp.com/envy",
        suggestions=["HP Spectre x360", "HP Pavilion"]
    ),
    "hp elitebook 840": LaptopDetails(
        model_name="HP EliteBook 840 G9",
        price="₹120,267",
        processor="12th Gen Intel Core i7-1265U",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="14\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.hp.com/elitebook",
        suggestions=["HP EliteBook 850", "HP ProBook"]
    ),
    "hp probook 450": LaptopDetails(
        model_name="HP ProBook 450 G10",
        price="₹74,617",
        processor="13th Gen Intel Core i5-1335U",
        ram="8 GB DDR4",
        storage="256 GB SSD",
        display="15.6\" FHD",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.hp.com/probook",
        suggestions=["HP ProBook 440", "HP EliteBook 840"]
    ),
    "hp omen 16": LaptopDetails(
        model_name="HP OMEN 16 Gaming",
        price="₹107,817",
        processor="Intel Core i7-13700HX",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="16.1\" QHD 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.hp.com/omen",
        suggestions=["HP Victus", "ASUS ROG"]
    ),
    
    # Lenovo Series
    "lenovo thinkpad x1 carbon": LaptopDetails(
        model_name="ThinkPad X1 Carbon Gen 11",
        price="₹120,267",
        processor="Intel Core i7-1365U",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" WUXGA",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.lenovo.com/thinkpad-x1",
        suggestions=["ThinkPad T14", "ThinkPad X1 Yoga"]
    ),
    "lenovo thinkpad t14": LaptopDetails(
        model_name="ThinkPad T14 Gen 4",
        price="₹99,517",
        processor="Intel Core i7-1365U",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="14\" WUXGA",
        graphics="Intel Iris Xe",
        os="Windows 11 Pro",
        source_url="https://www.lenovo.com/thinkpad-t14",
        suggestions=["ThinkPad T16", "ThinkPad X1 Carbon"]
    ),
    "lenovo ideapad 3": LaptopDetails(
        model_name="IdeaPad 3 15",
        price="₹37,267",
        processor="AMD Ryzen 5 5500U",
        ram="8 GB DDR4",
        storage="256 GB SSD",
        display="15.6\" FHD",
        graphics="AMD Radeon",
        os="Windows 11 Home S",
        source_url="https://www.lenovo.com/ideapad",
        suggestions=["IdeaPad 5", "ThinkPad E14"]
    ),
    "lenovo legion 5": LaptopDetails(
        model_name="Legion 5 Pro Gen 8",
        price="₹124,417",
        processor="AMD Ryzen 7 7745HX",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="16\" WQXGA 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.lenovo.com/legion",
        suggestions=["Legion 7", "ROG Strix"]
    ),
    "lenovo yoga 9i": LaptopDetails(
        model_name="Yoga 9i Gen 8",
        price="₹141,017",
        processor="Intel Core i7-1360P",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" 4K OLED Touch",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.lenovo.com/yoga",
        suggestions=["Yoga 7i", "HP Spectre x360"]
    ),
    
    # ASUS Series
    "asus rog zephyrus": LaptopDetails(
        model_name="ROG Zephyrus G14",
        price="₹132,717",
        processor="AMD Ryzen 9 7940HS",
        ram="16 GB DDR5",
        storage="1 TB SSD",
        display="14\" QHD+ 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.asus.com/rog-zephyrus",
        suggestions=["ROG Strix", "Razer Blade 14"]
    ),
    "asus rog strix": LaptopDetails(
        model_name="ROG Strix G16",
        price="₹116,117",
        processor="Intel Core i7-13650HX",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="16\" FHD 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.asus.com/rog-strix",
        suggestions=["ROG Zephyrus", "Legion 5"]
    ),
    "asus zenbook 14": LaptopDetails(
        model_name="ZenBook 14 OLED",
        price="₹74,617",
        processor="Intel Core i5-1340P",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" 2.8K OLED",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.asus.com/zenbook",
        suggestions=["ZenBook 13", "Dell XPS 13"]
    ),
    "asus vivobook 15": LaptopDetails(
        model_name="VivoBook 15",
        price="₹45,567",
        processor="Intel Core i5-1235U",
        ram="8 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD",
        graphics="Intel UHD",
        os="Windows 11 Home",
        source_url="https://www.asus.com/vivobook",
        suggestions=["VivoBook 14", "HP Pavilion 15"]
    ),
    "asus tuf gaming": LaptopDetails(
        model_name="TUF Gaming A15",
        price="₹82,917",
        processor="AMD Ryzen 7 7735HS",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD 144Hz",
        graphics="NVIDIA RTX 4050",
        os="Windows 11 Home",
        source_url="https://www.asus.com/tuf",
        suggestions=["ROG Strix", "Dell G15"]
    ),
    
    # Acer Series
    "acer swift 3": LaptopDetails(
        model_name="Swift 3 SF314",
        price="₹58,017",
        processor="Intel Core i5-1335U",
        ram="8 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" FHD IPS",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.acer.com/swift",
        suggestions=["Swift 5", "ZenBook 14"]
    ),
    "acer predator helios": LaptopDetails(
        model_name="Predator Helios 300",
        price="₹107,817",
        processor="Intel Core i7-12700H",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" QHD 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.acer.com/predator",
        suggestions=["Nitro 5", "ROG Strix"]
    ),
    "acer nitro 5": LaptopDetails(
        model_name="Nitro 5 AN515",
        price="₹70,467",
        processor="Intel Core i5-12500H",
        ram="8 GB DDR4",
        storage="512 GB SSD",
        display="15.6\" FHD 144Hz",
        graphics="NVIDIA RTX 4050",
        os="Windows 11 Home",
        source_url="https://www.acer.com/nitro",
        suggestions=["TUF Gaming", "Dell G15"]
    ),
    
    # Microsoft Surface
    "surface laptop 5": LaptopDetails(
        model_name="Surface Laptop 5",
        price="₹82,917",
        processor="Intel Core i5-1235U",
        ram="8 GB LPDDR5",
        storage="256 GB SSD",
        display="13.5\" PixelSense Touch",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.microsoft.com/surface-laptop",
        suggestions=["Surface Pro 9", "Dell XPS 13"]
    ),
    "surface pro 9": LaptopDetails(
        model_name="Surface Pro 9",
        price="₹82,917",
        processor="Intel Core i5-1235U",
        ram="8 GB LPDDR5",
        storage="128 GB SSD",
        display="13\" PixelSense 120Hz",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.microsoft.com/surface-pro",
        suggestions=["Surface Laptop 5", "iPad Pro"]
    ),
    
    # Samsung
    "samsung galaxy book3": LaptopDetails(
        model_name="Galaxy Book3 Pro",
        price="₹103,667",
        processor="Intel Core i7-1360P",
        ram="16 GB LPDDR5",
        storage="512 GB SSD",
        display="14\" 3K AMOLED 120Hz",
        graphics="Intel Iris Xe",
        os="Windows 11 Home",
        source_url="https://www.samsung.com/galaxy-book",
        suggestions=["Galaxy Book3 Ultra", "Dell XPS 13"]
    ),
    
    # Razer
    "razer blade 14": LaptopDetails(
        model_name="Razer Blade 14 (2023)",
        price="₹182,517",
        processor="AMD Ryzen 9 7940HS",
        ram="16 GB DDR5",
        storage="1 TB SSD",
        display="14\" QHD+ 165Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.razer.com/blade-14",
        suggestions=["Blade 15", "ROG Zephyrus"]
    ),
    "razer blade 15": LaptopDetails(
        model_name="Razer Blade 15 (2023)",
        price="₹207,417",
        processor="Intel Core i7-13800H",
        ram="16 GB DDR5",
        storage="1 TB SSD",
        display="15.6\" QHD 240Hz",
        graphics="NVIDIA RTX 4070",
        os="Windows 11 Home",
        source_url="https://www.razer.com/blade-15",
        suggestions=["Blade 14", "MSI Stealth"]
    ),
    
    # MSI
    "msi stealth 15": LaptopDetails(
        model_name="MSI Stealth 15M",
        price="₹116,117",
        processor="Intel Core i7-1280P",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD 144Hz",
        graphics="NVIDIA RTX 4060",
        os="Windows 11 Home",
        source_url="https://www.msi.com/stealth",
        suggestions=["MSI Raider", "ROG Zephyrus"]
    ),
    "msi katana": LaptopDetails(
        model_name="MSI Katana 15",
        price="₹82,917",
        processor="Intel Core i7-12650H",
        ram="16 GB DDR5",
        storage="512 GB SSD",
        display="15.6\" FHD 144Hz",
        graphics="NVIDIA RTX 4050",
        os="Windows 11 Home",
        source_url="https://www.msi.com/katana",
        suggestions=["MSI Stealth", "Nitro 5"]
    ),
}


# ============================================================================
# SEARCH & SUGGEST FUNCTIONS
# ============================================================================

def search_laptops(query: str) -> List[dict]:
    """
    Returns a list of matching laptops as suggestions (for chips).
    Each result has: key, model_name, price
    """
    if not query or len(query) < 2:
        return []
    
    query_lower = query.lower().strip()
    results = []
    
    # Extract numbers from query for model number matching
    query_numbers = re.findall(r'\d+', query_lower)
    
    for key, details in LAPTOP_DATABASE.items():
        score = 0
        
        # Exact key match
        if query_lower == key:
            score = 100
        # Key contains query
        elif query_lower in key:
            score = 80
        # Query contains key
        elif key in query_lower:
            score = 70
        else:
            # Word matching
            query_words = set(query_lower.split())
            key_words = set(key.split())
            common_words = query_words & key_words
            
            if len(common_words) >= 2:
                score = 60
            elif len(common_words) == 1:
                # Check if it's an important word
                important = ['dell', 'hp', 'lenovo', 'asus', 'acer', 'apple', 'macbook', 
                            'thinkpad', 'latitude', 'precision', 'xps', 'inspiron',
                            'spectre', 'envy', 'omen', 'elitebook', 'probook',
                            'rog', 'zenbook', 'vivobook', 'tuf',
                            'legion', 'yoga', 'ideapad',
                            'swift', 'predator', 'nitro',
                            'surface', 'galaxy', 'razer', 'blade', 'msi']
                if any(w in important for w in common_words):
                    score = 40
            
            # Number matching (e.g., "3410" matches "latitude 3410")
            if query_numbers:
                for num in query_numbers:
                    if num in key:
                        score = max(score, 50)
                    # Partial number match (54 matches 5410, 5420, etc.)
                    elif len(num) >= 2:
                        key_numbers = re.findall(r'\d+', key)
                        for key_num in key_numbers:
                            # Match first 2 digits (54xx series)
                            if key_num[:2] == num[:2]:
                                score = max(score, 45)
                            elif key_num.startswith(num) or num in key_num:
                                score = max(score, 40)
        
        if score > 0:
            results.append({
                'key': key,
                'model_name': details.model_name,
                'price': details.price,
                'score': score
            })
    
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    
    # If query looks like a specific model not in DB, add it as first option for API fetch
    if len(query) > 5 and query_numbers:
        # Add the original query as a "search externally" option
        results.insert(0, {
            'key': query,
            'model_name': f"🔍 Search: {query.title()}",
            'price': "Fetch from web",
            'score': 200  # Highest priority
        })
    
    return results[:8]


def find_laptop(query: str) -> Optional[LaptopDetails]:
    """Finds a laptop in the database using fuzzy matching."""
    query_lower = query.lower().strip()
    
    # Exact match
    if query_lower in LAPTOP_DATABASE:
        return LAPTOP_DATABASE[query_lower]
    
    # Use search to find best match
    results = search_laptops(query)
    if results and results[0]['score'] >= 40:
        return LAPTOP_DATABASE[results[0]['key']]
    
    return None


def get_suggestions(query: str) -> List[str]:
    """Returns relevant suggestions based on query."""
    results = search_laptops(query)
    return [r['model_name'] for r in results[:5]]


def get_laptop_details(model_number: str, api_keys: dict = None) -> LaptopDetails:
    """
    Main entry point. Finds laptop specs using:
    1. Static database (instant)
    2. API cache (fast)
    3. External APIs (Best Buy, Google, etc.)
    """
    # 1. Try static database first
    result = find_laptop(model_number)
    if result:
        return result
    
    # 2. Try Best Buy API (free, good data)
    try:
        from services.bestbuy_api import get_laptop_from_bestbuy
        
        bestbuy_key = (api_keys or {}).get('bestbuy')
        if bestbuy_key:
            bb_result = get_laptop_from_bestbuy(model_number, bestbuy_key)
            if bb_result:
                print(f"Found via Best Buy API: {model_number}")
                return bb_result
    except Exception as e:
        print(f"Best Buy API failed: {e}")
    
    # 3. Try generic API fetcher (cache + web scraping)
    try:
        from services.api_fetcher import fetch_laptop_from_apis
        
        api_result = fetch_laptop_from_apis(model_number, api_keys or {})
        
        if api_result:
            # Convert to LaptopDetails
            return LaptopDetails(
                model_name=api_result.get('model_name', model_number),
                price=api_result.get('price'),
                processor=api_result.get('processor'),
                ram=api_result.get('ram'),
                storage=api_result.get('storage'),
                display=api_result.get('display'),
                graphics=api_result.get('graphics'),
                os=api_result.get('os'),
                source_url=api_result.get('source_url', ''),
                suggestions=get_suggestions(model_number)
            )
    except Exception as e:
        print(f"API fetch failed: {e}")
    
    # 3. Not found anywhere - return helpful error with suggestions
    suggestions = get_suggestions(model_number)
    if suggestions:
        raise Exception(f"Laptop not found. Did you mean: {', '.join(suggestions)}")
    else:
        raise Exception(f"Laptop '{model_number}' not found. Try: Dell XPS 15, MacBook Air M2, HP Spectre x360")


# ============================================================================
# MERGE CSV DATABASE WITH STATIC DATABASE
# ============================================================================
# CSV data takes precedence (newer data)
LAPTOP_DATABASE.update(CSV_LAPTOPS)
