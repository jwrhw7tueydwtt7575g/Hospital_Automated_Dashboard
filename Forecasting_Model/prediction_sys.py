import os
import pandas as pd
import joblib
from pymongo import MongoClient
from dotenv import load_dotenv

# ====== Step 1: Load Environment Variables ======
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("❌ MONGO_URI not found in environment variables!")

DB_NAME = "Hospital_Stock"
COLLECTION_NAME = "predicted_dataset"

# ====== Step 2: Connect to MongoDB ======
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

# ====== Step 3: Load Trained Models ======
models = joblib.load("hospital_inventory_models.joblib")

# ====== Step 4: Forecast Function ======
def forecast_for_month(models, year, month):
    target = pd.Timestamp(year=year, month=month, day=1)
    predictions = []

    for item, m in models.items():
        future = m.make_future_dataframe(periods=24, freq='MS')
        fcst = m.predict(future)
        row = fcst[fcst['ds'] == target]

        if not row.empty:
            yhat = int(round(row['yhat'].values[0]))  # integer prediction
        else:
            yhat = None

        predictions.append({
            "item_name": item,
            "predicted_quantity": max(0, yhat) if yhat is not None else None
        })

    return predictions

# ====== Step 5: Predict and Store in One Doc ======
def predict_and_store(year, month):
    predictions = forecast_for_month(models, year, month)

    if predictions:
        document = {
            "year": year,
            "month": month,
            "predictions": predictions
        }
        # If document exists, replace instead of adding new
        collection.update_one(
            {"year": year, "month": month},
            {"$set": document},
            upsert=True
        )
        print(f"✅ Stored predictions for {month}/{year} in MongoDB.")
    else:
        print("⚠️ No predictions generated.")

# ====== Example Run ======
if __name__ == "__main__":
    # 2024 full year
    predict_and_store(2024, 1)
    predict_and_store(2024, 2)
    predict_and_store(2024, 3)
    predict_and_store(2024, 4)
    predict_and_store(2024, 5)
    predict_and_store(2024, 6)
    predict_and_store(2024, 7)
    predict_and_store(2024, 8)
    predict_and_store(2024, 9)
    predict_and_store(2024, 10)
    predict_and_store(2024, 11)
    predict_and_store(2024, 12)

    # 2025 until May
    predict_and_store(2025, 1)
    predict_and_store(2025, 2)
    predict_and_store(2025, 3)
    predict_and_store(2025, 4)
    predict_and_store(2025, 5)
