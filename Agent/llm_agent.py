import os
import pymongo
import requests
from dotenv import load_dotenv

# Load environment variables from the Forecasting_Model/.env file
env_path = os.path.join(os.path.dirname(__file__), '../Forecasting_Model/.env')
load_dotenv(env_path)

# Get environment variables
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_API_URL = os.getenv('GROQ_API_URL', "https://api.groq.com/openai/v1/chat/completions")
MONGO_URI = os.getenv('MONGO_URI')

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

if not MONGO_URI:
    raise ValueError("MONGO_URI not found in environment variables.")

def generate_supplier_email(logs):
    """
    Use Groq API (LLaMA model) to generate a supplier email from monitoring agent logs.
    """
    prompt = (
        "You are an assistant for Swargate Multispeciality Hospital inventory management. "
        "Given the following stock comparison details, generate a professional email to suppliers. "
        "Only use @vit.edu emails for contact.\n\n"
        "Please visit the supplier portal to submit your bid and view details: http://127.0.0.1:8000\n\n"
        "At the end of the email, sign off with:\n\nBest regards,\nVivek Chaudhari\n"
    )

    for log in logs:
        prompt += f"Item: {log.get('item_name', 'Unknown')}\nDetail: {log.get('detail', '')}\n"

    prompt += "\nMake the email clear, actionable, and polite."

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "llama3-70b-8192",  # Changed from mixtral to valid Groq LLaMA model
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ]
    }

    print("\n--- Sending request to Groq API ---")
    print(f"Model: {data['model']}")
    print(f"Prompt:\n{prompt}\n")

    response = requests.post(GROQ_API_URL, headers=headers, json=data)
    if response.status_code != 200:
        raise RuntimeError(f"Groq API request failed: {response.status_code} - {response.text}")

    result_json = response.json()
    if 'choices' in result_json and result_json['choices']:
        return result_json['choices'][0]['message']['content']
    else:
        raise ValueError("No valid response from LLaMA model.")

def run_llm_agent():
    """
    Fetch latest hospital stock logs, generate supplier email, and save to MongoDB.
    """
    client = pymongo.MongoClient(MONGO_URI)
    db = client['Hospital_Stock']

    log_collection = db['Log_Monitoring_agent']
    llm_collection = db['llm']

    # Fetch latest comparison log
    latest_log = log_collection.find_one(sort=[('_id', -1)])
    if not latest_log or 'items' not in latest_log:
        print('No monitoring agent logs found.')
        return None

    logs = latest_log['items']

    # Generate email using LLaMA model
    email_text = generate_supplier_email(logs)

    # Save to llm collection
    llm_doc = {
        'comparison': latest_log.get('comparison', ''),
        'items': logs,
        'generated_email': email_text
    }
    llm_collection.insert_one(llm_doc)

    print("\n✅ Generated email and saved to llm collection.")
    print("\n--- Generated Email ---\n")
    print(email_text)

    return email_text

if __name__ == "__main__":
    run_llm_agent()
