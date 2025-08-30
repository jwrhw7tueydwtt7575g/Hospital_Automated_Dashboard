import os
import subprocess
from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# In-memory store for bids (replace with DB for production)
bids = []

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/submit_bid', methods=['POST'])
def submit_bid():
    name = request.form['supplierName']
    price = float(request.form['price'])
    location = request.form['location']
    file = request.files['dataset']
    filename = secure_filename(file.filename)
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    # Only keep the lowest bid
    global bids
    if not bids or price < bids[0]['price']:
        bids = [{
            'name': name,
            'price': price,
            'location': location,
            'filename': filename
        }]
        return jsonify({'success': True, 'price': price, 'name': name})
    else:
        return jsonify({'success': False, 'price': bids[0]['price'], 'name': bids[0]['name']})

@app.route('/get_lowest_bid')
def get_lowest_bid():
    if bids:
        return jsonify({'price': bids[0]['price'], 'name': bids[0]['name'], 'location': bids[0]['location']})
    else:
        return jsonify({'price': None, 'name': None, 'location': None})

# Endpoint to trigger capture.py
@app.route('/run_capture_agent', methods=['POST'])
def run_capture_agent():
    try:
        agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../Agent/capture.py'))
        result = subprocess.run(['python', agent_path], capture_output=True, text=True)
        if result.returncode != 0:
            return jsonify({'success': False, 'error': result.stderr})
        return jsonify({'success': True, 'output': result.stdout})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=8000)
from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# In-memory store for bids (replace with DB for production)
bids = []

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/submit_bid', methods=['POST'])
def submit_bid():
    name = request.form['supplierName']
    price = float(request.form['price'])
    location = request.form['location']
    file = request.files['dataset']
    filename = secure_filename(file.filename)
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    # Only keep the lowest bid
    global bids
    if not bids or price < bids[0]['price']:
        bids = [{
            'name': name,
            'price': price,
            'location': location,
            'filename': filename
        }]
        return jsonify({'success': True, 'price': price, 'name': name})
    else:
        return jsonify({'success': False, 'price': bids[0]['price'], 'name': bids[0]['name']})

@app.route('/get_lowest_bid')
def get_lowest_bid():
    if bids:
        return jsonify({'price': bids[0]['price'], 'name': bids[0]['name'], 'location': bids[0]['location']})
    else:
        return jsonify({'price': None, 'name': None, 'location': None})

# Endpoint to trigger capture.py
import subprocess
@app.route('/run_capture_agent', methods=['POST'])
def run_capture_agent():
    try:
        agent_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../Agent/capture.py'))
        result = subprocess.run(['python', agent_path], capture_output=True, text=True)
        if result.returncode != 0:
            return jsonify({'success': False, 'error': result.stderr})
        return jsonify({'success': True, 'output': result.stdout})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=8000)
from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# In-memory store for bids (replace with DB for production)
bids = []

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/submit_bid', methods=['POST'])
def submit_bid():
    name = request.form['supplierName']
    price = float(request.form['price'])
    location = request.form['location']
    file = request.files['dataset']
    filename = secure_filename(file.filename)
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    # Only keep the lowest bid
    global bids
    if not bids or price < bids[0]['price']:
        bids = [{
            'name': name,
            'price': price,
            'location': location,
            'filename': filename
        }]
        return jsonify({'success': True, 'price': price, 'name': name})
    else:
        return jsonify({'success': False, 'price': bids[0]['price'], 'name': bids[0]['name']})

@app.route('/get_lowest_bid')
def get_lowest_bid():
    if bids:
        return jsonify({'price': bids[0]['price'], 'name': bids[0]['name'], 'location': bids[0]['location']})
    else:
        return jsonify({'price': None, 'name': None, 'location': None})

if __name__ == "__main__":
    app.run(debug=True, port=8000)
