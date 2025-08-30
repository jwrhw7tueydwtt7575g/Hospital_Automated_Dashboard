import os
from dotenv import load_dotenv
from pymongo import MongoClient
import pandas as pd
import matplotlib.pyplot as plt

# Load environment variables
load_dotenv(r'c:\Users\mohan\Desktop\Cortex AI Hackthon\Forecasting_Model\.env')
MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["Hospital_Stock"]
predicted_collection = db["predicted_dataset"]
stock_collection = db["hospital_current_dataset"]

def plot_bar(items, quantities, title, ylabel):
    fig_width = max(10, len(items) * 0.7)
    plt.figure(figsize=(fig_width, 6))
    bars = plt.bar(items, quantities, color="skyblue", edgecolor="black")
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height, f"{int(height)}", 
                 ha="center", va="bottom", fontsize=9, fontweight="bold")
    plt.title(title, fontsize=16, fontweight="bold")
    plt.xlabel("Item", fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.xticks(rotation=45, ha="right", fontsize=10)
    plt.tight_layout()
    plt.show()

def get_month_year():
    month = int(input("Enter month number (e.g., 8 for August): "))
    year = int(input("Enter year (e.g., 2025): "))
    return month, year

def plot_predicted_stock():
    month, year = get_month_year()
    data = list(predicted_collection.find({"month": month, "year": year}, {"_id": 0, "item": 1, "predicted_amount": 1}))
    if not data:
        print("No predicted stock data found for that month/year.")
        return
    df = pd.DataFrame(data)
    plot_bar(df["item"], df["predicted_amount"], f"Predicted Stock for {month}/{year}", "Predicted Amount")

def plot_hospital_stock():
    month, year = get_month_year()
    doc = stock_collection.find_one({"month": month, "year": year}, {"_id": 0})
    if not doc:
        print("No hospital stock data found for that month/year.")
        return
    items = []
    quantities = []
    for k, v in doc.items():
        if k in ["year", "month"]:
            continue
        items.append(k)
        quantities.append(v.get("quantity_used", 0))
    plot_bar(items, quantities, f"Hospital Stock for {month}/{year}", "Quantity Used")

if __name__ == "__main__":
    print("Choose plot type:")
    print("1. Predicted Stock Plot")
    print("2. Hospital Stock Plot")
    choice = input("Enter 1 or 2: ")
    if choice == "1":
        plot_predicted_stock()
    elif choice == "2":
        plot_hospital_stock()
    else:
        print("Invalid choice.")
