from flask import Flask, render_template, request, jsonify, redirect, url_for
# ...existing code...
from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os

app = Flask(__name__)

# API to get supplied stock for a given month/year
@app.route('/api/supplied_stock', methods=['GET'])
def get_supplied_stock():
	month = request.args.get('month', type=int)
	year = request.args.get('year', type=int)
	try:
		supplied_collection = db['Supplied_Stock']
		query = {}
		if month and year:
			query = {'month': month, 'year': year}
		elif year:
			query = {'year': year}
		# Find the latest document for the given query (month/year or just year)
		doc = supplied_collection.find_one(query, sort=[('_id', -1)])
		if not doc:
			# If no document found, return the latest overall
			doc = supplied_collection.find_one(sort=[('_id', -1)])
		if not doc:
			return jsonify({'error': 'No supplied stock data found.'}), 404
		items = []
		for k, v in doc.items():
			if k in ['_id', 'year', 'month']:
				continue
			items.append({'item_name': k, 'quantity_sended': v.get('quantity_sended', 0)})
		supplier_name = doc.get('supplier_name', '')
		price = doc.get('price', '')
		for item in items:
			item['supplier_name'] = supplier_name
			item['price'] = price
		return jsonify(items)
	except Exception as e:
		return jsonify({'error': str(e)}), 500

# --- Monitoring Agent Integration ---
import io
import base64
import matplotlib.pyplot as plt
import sys, os
import importlib.util
AGENT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../Agent'))
MODULE_PATH = os.path.join(AGENT_PATH, 'monitoring_agent.py')
spec = importlib.util.spec_from_file_location('monitoring_agent', MODULE_PATH)
monitoring_agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitoring_agent)
get_monitoring_comparison = monitoring_agent.get_monitoring_comparison

# Monitoring Agent UI route
@app.route('/monitoring')
def monitoring():
	return render_template('monitoring.html')

# Monitoring Agent API route
@app.route('/api/monitoring_compare', methods=['POST'])
def api_monitoring_compare():
	data = request.get_json()
	month1 = int(data.get('month1'))
	year1 = int(data.get('year1'))
	month2 = int(data.get('month2'))
	year2 = int(data.get('year2'))
	try:
		result = get_monitoring_comparison(month1, year1, month2, year2)
		if result.get('error'):
			return jsonify({'success': False, 'error': result['error']})
		return jsonify({
			'success': True,
			'item_names': result['items'],
			'current_quantities': result['current'],
			'predicted_quantities': result['predicted'],
			'tooltips': result.get('tooltips', []),
			'colors': result.get('colors', [])
		})
	except Exception as e:
		return jsonify({'success': False, 'error': str(e)})
@app.route('/api/monitoring_graph', methods=['POST'])
def api_monitoring_graph():
	data = request.get_json()
	month1 = int(data.get('month1'))
	year1 = int(data.get('year1'))
	month2 = int(data.get('month2'))
	year2 = int(data.get('year2'))
	result = get_monitoring_comparison(month1, year1, month2, year2)
	if result.get('error'):
		return jsonify({'success': False, 'error': result['error']})
	# Generate matplotlib plot
	import matplotlib as mpl
	mpl.rcParams.update({
		'font.size': 13,
		'font.family': 'DejaVu Sans',
		'axes.titlesize': 20,
		'axes.titleweight': 'bold',
		'axes.labelsize': 15,
		'xtick.labelsize': 12,
		'ytick.labelsize': 13,
		'legend.fontsize': 14
	})
	fig, ax = plt.subplots(figsize=(12, 5))
	x = range(len(result['items']))
	bars = ax.bar(x, result['current'], color=result['colors'], label='Current Stock', zorder=2)
	ax.plot(x, result['predicted'], color='#1976d2', linestyle='dashed', marker='o', label='Predicted Stock', linewidth=3, markersize=8, zorder=3)
	ax.set_xticks(x)
	ax.set_xticklabels(result['items'], rotation=30, ha='right', fontweight='bold')
	ax.set_ylabel('Quantity', fontweight='bold')
	ax.set_title(f"Stock Comparison: {month1}/{year1} (Current) vs {month2}/{year2} (Predicted)", color='#1976d2', fontsize=22, fontweight='bold', pad=20)
	ax.legend(loc='upper right', frameon=False)
	ax.grid(True, linestyle=':', alpha=0.3, zorder=1)
	# Annotate bars
	for i, bar in enumerate(bars):
		diff = result['current'][i] - result['predicted'][i]
		if diff >= 0:
			ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+10, f'+{diff}', ha='center', va='bottom', color='green', fontweight='bold', fontsize=14)
		else:
			ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+10, f'Need {abs(diff)}', ha='center', va='bottom', color='red', fontweight='bold', fontsize=14)
	plt.tight_layout(pad=2)
	buf = io.BytesIO()
	plt.savefig(buf, format='png')
	plt.close(fig)
	buf.seek(0)
	img_base64 = base64.b64encode(buf.read()).decode('utf-8')
	img_uri = f"data:image/png;base64,{img_base64}"
	return jsonify({'success': True, 'img': img_uri})
	month1 = int(data.get('month1'))
	year1 = int(data.get('year1'))
	month2 = int(data.get('month2'))
	year2 = int(data.get('year2'))
	try:
		result = get_monitoring_comparison(month1, year1, month2, year2)
		if result.get('error'):
			return jsonify({'success': False, 'error': result['error']})
		return jsonify({
			'success': True,
			'item_names': result['items'],
			'current_quantities': result['current'],
			'predicted_quantities': result['predicted'],
			'tooltips': result.get('tooltips', []),
			'colors': result.get('colors', [])
		})
	except Exception as e:
		return jsonify({'success': False, 'error': str(e)})

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '../Forecasting_Model/.env'))
MONGO_URI = os.getenv('MONGO_URI')

# MongoDB setup
client = MongoClient(MONGO_URI)
db = client['Hospital_Stock']
predicted_collection = db['predicted_dataset']
stock_collection = db['hospital_current_dataset']

# API to get predicted stock for a given month/year
@app.route('/api/predicted_stock', methods=['GET'])
def get_predicted_stock():
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    if not month or not year:
        return jsonify({'error': 'Please provide month and year as integers'}), 400
    try:
        doc = predicted_collection.find_one({'month': month, 'year': year}, {'_id': 0, 'predictions': 1})
        if not doc or 'predictions' not in doc:
            return jsonify({'error': 'No predicted stock data found for that month/year.'}), 404
        items = [
            {'item_name': item.get('item_name', ''), 'predicted_quantity': item.get('predicted_quantity', 0)}
            for item in doc['predictions']
        ]
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# API to get hospital stock for a given month/year
@app.route('/api/hospital_stock', methods=['GET'])
def get_hospital_stock():
	month = request.args.get('month', type=int)
	year = request.args.get('year', type=int)
	if not month or not year:
		return jsonify({'error': 'Please provide month and year as integers'}), 400
	try:
		doc = stock_collection.find_one({'month': month, 'year': year}, {'_id': 0})
		if not doc:
			return jsonify({'error': 'No hospital stock data found for that month/year.'}), 404
		items = []
		for k, v in doc.items():
			if k in ['year', 'month']:
				continue
			items.append({'item_name': k, 'quantity': v.get('quantity_used', 0)})
		return jsonify(items)
	except Exception as e:
		return jsonify({'error': str(e)}), 500

# Dashboard route
@app.route('/')
def dashboard():
    return render_template('dashboard.html')

# LLM Agent API route
import importlib.util
import json
@app.route('/run_llm_agent', methods=['POST'])
def run_llm_agent():
	import subprocess
	import sys
	try:
		AGENT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '../Agent/llm_agent.py'))
		# Run llm_agent.py as a separate process
		result = subprocess.run([sys.executable, AGENT_PATH], capture_output=True, text=True)
		if result.returncode != 0:
			return jsonify({'success': False, 'error': result.stderr})
		# Optionally, parse stdout for email content
		return jsonify({'success': True, 'email': result.stdout})
	except Exception as e:
		return jsonify({'success': False, 'error': str(e)})



if __name__ == "__main__":
	# Run Flask app in debug mode for development
	app.run(debug=True)

# --- Monitoring Agent Integration ---
from Agent.monitoring_agent import get_monitoring_comparison

# Monitoring Agent UI route
@app.route('/monitoring')
def monitoring():
	return render_template('monitoring.html')

# Monitoring Agent API route
@app.route('/api/monitoring_compare', methods=['POST'])
def api_monitoring_compare():
	data = request.get_json()
	month1 = int(data.get('month1'))
	year1 = int(data.get('year1'))
	month2 = int(data.get('month2'))
	year2 = int(data.get('year2'))
	try:
		result = get_monitoring_comparison(month1, year1, month2, year2)
		# result: dict with keys 'item_names', 'current_quantities', 'predicted_quantities', 'shortages', etc.
		return jsonify({
			'success': True,
			'item_names': result['item_names'],
			'current_quantities': result['current_quantities'],
			'predicted_quantities': result['predicted_quantities'],
			'shortages': result.get('shortages', [])
		})
	except Exception as e:
		return jsonify({'success': False, 'error': str(e)})
