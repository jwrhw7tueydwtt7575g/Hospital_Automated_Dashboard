import pandas as pd
import numpy as np
from datetime import datetime

items = [
    "Blood Group O Negative Units (Universal Donor Blood)",
    "Syringes 5ml (Disposable, sterile)",
    "Surgical Gloves (Late-free, various sizes)",
    "Face Masks (3-ply disposable)",
    "Hand Sanitizer (70% alcohol-based)",
    "Paracetamol Tablets (500mg, pain & fever relief)",
    "Antibiotic Injections (e.g., Ceftriaxone 1g vial)",
    "Saline IV Bags 500ml (0.9% sodium chloride)",
    "Bag Valve Masks (Adult and Pediatric for resuscitation)",
    "Oxygen Masks with Tubing (For oxygen delivery)"
]

start_date = datetime(2015,8,1)
end_date = datetime(2025,7,1)
dates = pd.date_range(start=start_date, end=end_date, freq='MS')

production_offset = {
    items[0]: 3,
    items[1]: 24,
    items[2]: 24,
    items[3]: 12,
    items[4]: 12,
    items[5]: 36,
    items[6]: 36,
    items[7]: 12,
    items[8]: 60,
    items[9]: 36,
}
expiry_offset = {
    items[0]: 6,
    items[1]: 36,
    items[2]: 36,
    items[3]: 24,
    items[4]: 24,
    items[5]: 48,
    items[6]: 48,
    items[7]: 24,
    items[8]: 120,
    items[9]: 72,
}
base_usage = {
    items[0]: 8,
    items[1]: 100,
    items[2]: 350,
    items[3]: 1200,
    items[4]: 30,
    items[5]: 200,
    items[6]: 60,
    items[7]: 50,
    items[8]: 5,
    items[9]: 15,
}

records = []
np.random.seed(42)

for date in dates:
    for item in items:
        prod_date = date - pd.DateOffset(months=production_offset[item]) + pd.DateOffset(days=np.random.randint(-5,5))
        exp_date = prod_date + pd.DateOffset(months=expiry_offset[item]) + pd.DateOffset(days=np.random.randint(-10,10))

        month = date.month
        if month in [11,12,1,2]:
            seasonal_factor = 1.3
        elif month in [6,7,8]:
            seasonal_factor = 0.9
        else:
            seasonal_factor = 1.0

        noise = np.random.normal(loc=1.0, scale=0.1)
        quantity_used = int(base_usage[item]*seasonal_factor*noise)
        quantity_used = max(quantity_used, 1)

        records.append({
            'record_date': date.strftime('%Y-%m-%d'),
            'item_name': item,
            'production_date': prod_date.strftime('%Y-%m-%d'),
            'expiry_date': exp_date.strftime('%Y-%m-%d'),
            'quantity_used': quantity_used
        })

df = pd.DataFrame(records)
df.to_csv("hospital_inventory_10_years.csv", index=False)
print("Data generation complete. CSV file created: hospital_inventory_10_years.csv")