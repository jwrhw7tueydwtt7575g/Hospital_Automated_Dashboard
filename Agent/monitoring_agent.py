import pymongo
from dotenv import load_dotenv
import os

def get_monitoring_comparison(month1, year1, month2, year2):
    load_dotenv(os.path.join(os.path.dirname(__file__), '../Forecasting_Model/.env'))
    MONGO_URI = os.getenv('MONGO_URI')
    client = pymongo.MongoClient(MONGO_URI)
    db = client['Hospital_Stock']
    predicted_collection = db['predicted_dataset']
    stock_collection = db['hospital_current_dataset']
    log_collection = db['Log_Monitoring_agent']

    pred_doc = predicted_collection.find_one({'month': month2, 'year': year2}, {'_id': 0, 'predictions': 1})
    stock_doc = stock_collection.find_one({'month': month1, 'year': year1}, {'_id': 0})
    if not pred_doc or not stock_doc:
        return {
            'items': [], 'current': [], 'predicted': [], 'colors': [], 'tooltips': [], 'logs': [],
            'error': 'No data found for one or both months/years.'
        }
    items, predicted, current, colors, tooltips, mongo_logs = [], [], [], [], [], []
    for pred in pred_doc['predictions']:
        item = pred['item_name']
        predicted_qty = pred['predicted_quantity']
        current_qty = stock_doc.get(item, {}).get('quantity_used', 0)
        items.append(item)
        predicted.append(predicted_qty)
        current.append(current_qty)
        if current_qty < predicted_qty:
            colors.append('#e53935')
            shortage_val = predicted_qty - current_qty
            tooltips.append(f"Current: {current_qty}, Predicted: {predicted_qty}, Needed: {shortage_val}")
            mongo_logs.append({
                "item_name": item,
                "month_current": month1,
                "year_current": year1,
                "month_predicted": month2,
                "year_predicted": year2,
                "current_stock": current_qty,
                "predicted_stock": predicted_qty,
                "status": "shortage",
                "detail": f"For {item}, current stock is {current_qty}, predicted is {predicted_qty}. Needed: {shortage_val} more units."
            })
        else:
            colors.append('#43a047')
            surplus_val = current_qty - predicted_qty
            tooltips.append(f"Current: {current_qty}, Predicted: {predicted_qty}, Satisfied: {surplus_val} extra")
            mongo_logs.append({
                "item_name": item,
                "month_current": month1,
                "year_current": year1,
                "month_predicted": month2,
                "year_predicted": year2,
                "current_stock": current_qty,
                "predicted_stock": predicted_qty,
                "status": "surplus",
                "detail": f"For {item}, current stock is {current_qty}, predicted is {predicted_qty}. Satisfied: {surplus_val} extra units."
            })
    # Store all logs in MongoDB
    log_collection.insert_one({
        "comparison": f"Current: {month1}/{year1} vs Predicted: {month2}/{year2}",
        "items": mongo_logs
    })
    return {
        'items': items,
        'current': current,
        'predicted': predicted,
        'colors': colors,
        'tooltips': tooltips,
        'logs': mongo_logs,
        'error': None
    }
# Example usage for API:
# result = get_monitoring_comparison(8, 2015, 8, 2025)
# result['items'], result['current'], result['predicted'], result['colors'], result['tooltips']
