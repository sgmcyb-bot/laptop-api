# LaptopSpec Pro API

A comprehensive laptop specifications API with 216+ laptops from 20+ brands.

## Features
- 🔍 **Live Search** - Search for any laptop model
- 📱 **Beautiful UI** - Modern glassmorphism design
- 🇮🇳 **Indian Prices** - All prices in INR
- ⚡ **Fast** - Instant results from database
- 📊 **216+ Laptops** - Dell, HP, Lenovo, ASUS, Acer, Apple, MSI, Xiaomi, Realme, and more

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| GET | `/suggest?q=dell` | Live search suggestions |
| POST | `/search` | Get laptop specs |
| GET | `/search/{model}` | Get laptop specs by model |
| GET | `/api-status` | Check API status |

## Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Deployment

This app is ready to deploy on Render, Railway, or any Docker-compatible platform.

## Tech Stack
- FastAPI
- Python 3.11
- Pydantic
- CSV Database
