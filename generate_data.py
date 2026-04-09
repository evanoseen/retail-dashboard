import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

REGIONS = ["Ontario", "British Columbia", "Quebec", "Alberta", "Manitoba"]
SEGMENTS = ["Consumer", "Corporate", "Small Business"]
CATEGORIES = {
    "Technology":     ["Laptops", "Monitors", "Phones", "Printers", "Accessories"],
    "Office Supplies":["Paper", "Binders", "Pens & Pencils", "Storage", "Labels"],
    "Furniture":      ["Chairs", "Desks", "Bookcases", "Tables", "Cabinets"],
}
BASE_PRICE = {
    "Laptops": 1200, "Monitors": 400, "Phones": 800, "Printers": 350, "Accessories": 45,
    "Paper": 30, "Binders": 18, "Pens & Pencils": 12, "Storage": 55, "Labels": 8,
    "Chairs": 320, "Desks": 480, "Bookcases": 260, "Tables": 550, "Cabinets": 380,
}
PROFIT_MARGIN = {
    "Technology": 0.18, "Office Supplies": 0.35, "Furniture": 0.22,
}

rows = []
start = datetime(2022, 1, 1)

for i in range(4800):
    order_date = start + timedelta(days=random.randint(0, 1094))
    region = random.choices(REGIONS, weights=[40, 20, 20, 12, 8])[0]
    segment = random.choices(SEGMENTS, weights=[55, 30, 15])[0]
    category = random.choices(list(CATEGORIES.keys()), weights=[35, 40, 25])[0]
    sub_cat = random.choice(CATEGORIES[category])
    base = BASE_PRICE[sub_cat]
    qty = random.choices([1,2,3,4,5], weights=[50,25,12,8,5])[0]

    # seasonal boost Q4
    month = order_date.month
    seasonal = 1.3 if month in [10,11,12] else (1.1 if month in [7,8] else 1.0)
    price = round(base * seasonal * np.random.uniform(0.85, 1.15), 2)
    discount = random.choices([0, 0.05, 0.10, 0.20, 0.30], weights=[50,20,15,10,5])[0]
    sales = round(price * qty * (1 - discount), 2)
    profit = round(sales * PROFIT_MARGIN[category] * np.random.uniform(0.7, 1.3), 2)

    rows.append({
        "order_id":    f"CA-{order_date.year}-{10000+i}",
        "order_date":  order_date.strftime("%Y-%m-%d"),
        "region":      region,
        "segment":     segment,
        "category":    category,
        "sub_category": sub_cat,
        "quantity":    qty,
        "discount":    discount,
        "sales":       sales,
        "profit":      profit,
    })

df = pd.DataFrame(rows)
df.to_csv("data/sales_data.csv", index=False)
print(f"Generated {len(df)} rows")
print(df.head())
