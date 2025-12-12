# Scripts Directory

This directory contains utility scripts for the product manager package.

## Available Scripts

### load_data.py

Loads 50 sample Indian e-commerce electronic products into the database.

**Usage:**
```bash
python scripts/load_data.py
```

**Features:**
- Adds 50 diverse electronic products
- Uses realistic Indian product names and prices
- Distributes products across 10 Indian warehouses
- Provides loading statistics and summary

**Sample Products Include:**
- Smartphones from Xiaomi, Samsung, Realme, OnePlus, Vivo
- Laptops from HP, Lenovo, Dell, ASUS, Acer
- Headphones & Earbuds from boAt, Noise, Sony, JBL
- Smart TVs from Mi, Samsung, LG, OnePlus, Sony
- Tablets, Smartwatches, Cameras, Gaming devices
- Power Banks, Peripherals, Audio systems

**Warehouse Locations:**
- Mumbai Electronics Hub, Maharashtra
- Delhi Tech Centre, New Delhi
- Bangalore Silicon Valley, Karnataka
- Hyderabad Cyber Centre, Telangana
- Pune Electronics Park, Maharashtra
- Chennai IT Hub, Tamil Nadu
- Kolkata Tech Zone, West Bengal
- Ahmedabad Distribution Hub, Gujarat
- Jaipur Electronics Centre, Rajasthan
- Indore Tech Depot, Madhya Pradesh

## Creating Custom Scripts

You can create additional scripts in this directory to:
- Export data to CSV/JSON
- Generate reports
- Perform batch updates
- Import data from external sources
- Clean up old records

Example script structure:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from product_manager import ProductManager

pm = ProductManager()
# Your script logic here
```
