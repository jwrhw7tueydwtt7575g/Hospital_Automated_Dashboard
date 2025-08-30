import time
import pymongo
import os

# MongoDB setup
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../Forecasting_Model/.env'))
MONGO_URI = os.getenv('MONGO_URI')
client = pymongo.MongoClient(MONGO_URI)
db = client['Hospital_Stock']
supplied_stock = db['Supplied_Stock']

# Wait for 1 minute (portal validity)

import glob
from datetime import datetime, timedelta
print('Supplier portal is valid for 60 seconds...')
time.sleep(60)

# Find the latest file in uploads folder modified within last 1 min

uploads_dir = os.path.join(os.path.dirname(__file__), '../Supplier_Portal/uploads')
now = datetime.now()
latest_file = None
latest_mtime = None
print(f"[DEBUG] Looking for files in: {uploads_dir}")
for file in glob.glob(os.path.join(uploads_dir, '*')):
	mtime = datetime.fromtimestamp(os.path.getmtime(file))
	print(f"[DEBUG] Found file: {file}, modified: {mtime}")
	if (now - mtime).total_seconds() <= 60:
		if latest_mtime is None or mtime > latest_mtime:
			latest_file = file
			latest_mtime = mtime
if latest_file:
	print(f"[DEBUG] Latest file selected: {latest_file}")

if latest_file:
	# Parse CSV and store in requested nested object format
	import csv
	stock_data = {}
	extracted_year = None
	extracted_month = None
	first_row = None
	def extract_year_month(date_str):
		# Support DD-MM-YYYY and DD/MM/YYYY
		for sep in ['-', '/']:
			parts = date_str.split(sep)
			if len(parts) == 3:
				try:
					return int(parts[2]), int(parts[1])
				except:
					continue
		return None, None
	def parse_row(row):
		item_name = row.get('item_name')
		if not item_name:
			return None, None
		prod_date = row.get('production_date')
		exp_date = row.get('expiry_date')
		qty = row.get('quantity_sended')
		try:
			qty = int(qty)
		except:
			qty = 0
		return item_name, {
			'production_date': prod_date,
			'expiry_date': exp_date,
			'quantity_sended': qty
		}
	try:
		with open(latest_file, 'r', encoding='utf-8-sig') as f:
			reader = csv.DictReader(f)
			print(f"[DEBUG] CSV columns: {reader.fieldnames}")
			for idx, row in enumerate(reader):
				if idx == 0:
					first_row = row
				item_name, item_obj = parse_row(row)
				if item_name:
					stock_data[item_name] = item_obj
			print(f"[DEBUG] Parsed stock_data: {stock_data}")
	except UnicodeDecodeError:
		with open(latest_file, 'r', encoding='latin1') as f:
			reader = csv.DictReader(f)
			print(f"[DEBUG] CSV columns (latin1): {reader.fieldnames}")
			for idx, row in enumerate(reader):
				if idx == 0:
					first_row = row
				item_name, item_obj = parse_row(row)
				if item_name:
					stock_data[item_name] = item_obj
			print(f"[DEBUG] Parsed stock_data (latin1): {stock_data}")
	# Extract year and month from first row's record_date
	if first_row and 'record_date' in first_row and first_row['record_date']:
		extracted_year, extracted_month = extract_year_month(first_row['record_date'])
	doc = {
		'year': extracted_year if extracted_year else now.year,
		'month': extracted_month if extracted_month else now.month,
		**stock_data
	}
	print(f"[DEBUG] Final document to insert: {doc}")
	supplied_stock.insert_one(doc)
	print(f'Latest file parsed and saved to Supplied_Stock collection in requested format.')
else:
	print('[DEBUG] No file uploaded within the last minute.')

# Read the current bid from a shared file (or other IPC mechanism)
bid_file = os.path.join(os.path.dirname(__file__), '../Supplier_Portal/bid_lock.json')
if os.path.exists(bid_file):
	import json
	with open(bid_file, 'r') as f:
		bid_data = json.load(f)
	# Lock the bid and save to supplied_stock
	supplied_stock.insert_one({
		'name': bid_data['name'],
		'price': bid_data['price'],
		'location': bid_data['location'],
		'filename': bid_data['filename'],
		'finalized_at': str(__import__('datetime').datetime.now())
	})
	print('Bid finalized and saved to supplied_stock collection.')
else:
	print('No bid found to finalize.')
