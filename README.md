# Hospital Stock & Supplier Portal Dashboard

## Overview
This project is a comprehensive hospital inventory and supplier management system, designed for real-time stock tracking, supplier bidding, and automated stock monitoring. It leverages Flask, MongoDB, Python agents, and a modern HTML/JS frontend for seamless hospital-supplier collaboration.

---

## Features

### 1. Hospital Dashboard
- **Live Stock Visualization:** Interactive bar/line plots for current, predicted, and supplied stock using Chart.js.
- **Supplier Bid Marquee:** Shows the latest supplier and their bid price in a scrolling banner.
- **Monitoring Agent:** Compares current and predicted stock, highlights shortages, and visualizes gaps.
- **LLM Agent:** Generates supplier communication emails using a language model.
- **Map Integration:** Quick access to hospital location and directions.
- **Responsive UI:** Modern, mobile-friendly design with custom theming.

### 2. Supplier Portal
- **Bid Submission:** Suppliers can submit bids with price, location, and upload a CSV dataset.
- **File Upload:** Only CSV files are accepted for stock supply; files are auto-locked after a timer expires.
- **Lowest Bid Display:** Real-time feedback on the lowest bid and supplier.
- **Location Mapping:** Supplier location is used for route planning to the hospital.

### 3. Agents
- **capture.py:**
  - Parses uploaded CSVs, extracts year/month from `record_date`, and stores each item as a top-level key in MongoDB.
  - Handles flexible date formats and robust error handling.
- **replenishing_agent.py:**
  - Adds supplied stock (`quantity_sended`) to the current stock in the database.
  - Inserts new items if not already present.
- **monitoring_agent.py:**
  - Compares current and predicted stock for any month/year.
  - Returns shortages, surpluses, and generates data for dashboard plots.
- **llm_agent.py:**
  - Uses a language model to generate supplier communication emails based on current needs and bids.

---

## Folder Structure
```
Cortex AI Hackthon/
├── Agent/
│   ├── capture.py              # Parses supplier files and stores in MongoDB
│   ├── replenishing_agent.py   # Adds supplied stock to current stock
│   ├── monitoring_agent.py     # Compares and analyzes stock
│   └── llm_agent.py            # Generates supplier emails
├── Forecasting_Model/
│   └── .env                    # MongoDB URI and secrets
├── Hospital_Dashboard/
│   ├── main.py                 # Flask backend for hospital dashboard
│   ├── templates/
│   │   └── dashboard.html      # Main dashboard UI
│   └── static/
│       └── style.css           # Dashboard styles
├── Supplier_Portal/
│   ├── app.py                  # Flask backend for supplier portal
│   ├── templates/
│   │   └── dashboard.html      # Supplier portal UI
│   ├── static/
│   │   └── style.css           # Supplier portal styles
│   └── uploads/                # Uploaded CSV files
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # Project documentation
```

---

## Data Flow & Architecture
1. **Supplier uploads CSV** via the portal (columns: `record_date`, `item_name`, `production_date`, `expiry_date`, `quantity_sended`).
2. **capture.py** parses the file, extracts year/month, and stores each item as a top-level key in `Supplied_Stock` (MongoDB).
3. **replenishing_agent.py** adds the supplied quantities to the `Current_Stock` collection.
4. **Hospital dashboard** fetches and visualizes current, predicted, and supplied stock using `/api/hospital_stock`, `/api/predicted_stock`, and `/api/supplied_stock` endpoints.
5. **Monitoring agent** compares current and predicted stock, highlighting shortages and surpluses.
6. **LLM agent** can be triggered to generate supplier communication emails.

---

## API Endpoints
- **/api/hospital_stock?month=8&year=2025** — Returns current stock for the given month/year.
- **/api/predicted_stock?month=8&year=2025** — Returns predicted stock for the given month/year.
- **/api/supplied_stock?month=8&year=2025** — Returns supplied stock for the given month/year (for plotting).
- **/get_lowest_bid** — Returns the latest supplier bid (Supplier Portal).
- **/run_llm_agent** — Triggers the LLM agent to generate an email.

---

## Data Format Example
**Supplied Stock Document:**
```json
{
  "_id": "...",
  "year": 2025,
  "month": 8,
  "Blood Group O Negative Units (Universal Donor Blood)": {
    "production_date": "02/05/2015",
    "expiry_date": "11/11/2015",
    "quantity_sended": 6
  },
  ...
}
```

**CSV Columns:**
- `record_date` (DD-MM-YYYY or DD/MM/YYYY)
- `item_name`
- `production_date`
- `expiry_date`
- `quantity_sended`

---

## Setup Instructions
1. **Clone the repository**
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set up MongoDB**
   - Add your MongoDB URI to `Forecasting_Model/.env` as `MONGO_URI=...`
4. **Run the Supplier Portal**
   ```bash
   cd Supplier_Portal
   python app.py
   ```
5. **Run the Hospital Dashboard**
   ```bash
   cd Hospital_Dashboard
   python main.py
   ```
6. **Agents**
   - Agents are run automatically by the backend or can be triggered manually as scripts.

---

## UI/UX Details
- **Modern, responsive design** with custom color themes for hospital and supplier views.
- **Interactive plots** with animation, tooltips, and value highlighting.
- **Marquee banners** for real-time supplier bid updates.
- **Timer-based file locking** in the supplier portal for fair bidding.
- **Google Maps integration** for supplier-hospital route planning.

---

## Customization & Extensibility
- Update `.env` for your MongoDB URI and secrets.
- Adjust agent logic for your specific workflow or add new agents.
- Edit CSS in `static/style.css` for theming and branding.
- Add new endpoints or UI features as needed.

---

## License
MIT License

---
Built for the Cortex AI Hackathon. For questions or contributions, please open an issue or pull request.
