import os
import pandas as pd
from pymongo import MongoClient, ReplaceOne
from dotenv import load_dotenv

# Load .env
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("MONGO_URI not found in .env!")

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client["Hospital_Stock"]
collection = db["hospital_current_dataset"]

# Load CSV
csv_file = "hospital_inventory_10_years.csv"
df = pd.read_csv(csv_file)

# Parse dates
df['record_date'] = pd.to_datetime(df['record_date'], errors='coerce')
df['production_date'] = pd.to_datetime(df['production_date'], errors='coerce')
df['expiry_date'] = pd.to_datetime(df['expiry_date'], errors='coerce')

# Extract year & month from record_date
df['year'] = df['record_date'].dt.year
df['month'] = df['record_date'].dt.month

# Build and insert documents
bulk_ops = []
for (year, month), group in df.groupby(['year', 'month']):
    doc = {
        "year": int(year),
        "month": int(month)
    }
    for _, row in group.iterrows():
        doc[row['item_name']] = {
            "production_date": row['production_date'].strftime("%d/%m/%Y") if pd.notna(row['production_date']) else None,
            "expiry_date": row['expiry_date'].strftime("%d/%m/%Y") if pd.notna(row['expiry_date']) else None,
            "quantity_used": int(row['quantity_used']) if pd.notna(row['quantity_used']) else 0
        }
    bulk_ops.append(
        ReplaceOne({"year": doc["year"], "month": doc["month"]}, doc, upsert=True)
    )

if bulk_ops:
    collection.bulk_write(bulk_ops)
    print(f"Inserted/updated {len(bulk_ops)} documents.")
else:
    print("No data found.")
