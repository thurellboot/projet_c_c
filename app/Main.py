import os
import json
import yaml
from flask import Flask, jsonify, render_template
from azure.storage.blob import BlobServiceClient
from flask_caching import Cache

app = Flask(__name__)

# Configuration du Cache TTL 60s
app.config.from_mapping({"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 60})
cache = Cache(app)

# Configuration Azure
CONNECTION_STRING = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
CONTAINER_NAME = "content"

def get_parsed_data(blob_name):
    """Télécharge et parse le fichier. Simule des données si pas de connexion."""
    if not CONNECTION_STRING:
        print(f"DEBUG LOCAL: Simulation pour {blob_name}")
        return ["Donnée simulée 1", "Donnée simulée 2"]

    try:
        service_client = BlobServiceClient.from_connection_string(CONNECTION_STRING)
        blob_client = service_client.get_blob_client(container=CONTAINER_NAME, blob=blob_name)
        stream = blob_client.download_blob().readall()
        
        if blob_name.endswith('.yaml') or blob_name.endswith('.yml'):
            return yaml.safe_load(stream)
        return json.loads(stream)
    except Exception as e:
        print(f"Erreur lecture {blob_name}: {e}")
        return None

@app.route('/')
def index():
    """Interface web minimale"""
    return render_template('index.html')

@app.route('/api/events', methods=['GET'])
@cache.cached()
def get_events():
    data = get_parsed_data("events.json")
    if data is None:
        return jsonify({"status": "error", "message": "Events not found"}), 500
    return jsonify({"items": data}), 200

@app.route('/api/news', methods=['GET'])
@cache.cached()
def get_news():
    data = get_parsed_data("news.json")
    if data is None:
        return jsonify({"status": "error", "message": "News not found"}), 500
    return jsonify({"items": data}), 200

@app.route('/api/faq', methods=['GET'])
@cache.cached()
def get_faq():
    data = get_parsed_data("faq.yaml")
    if data is None:
        return jsonify({"status": "error", "message": "FAQ not found"}), 500
    return jsonify({"items": data}), 200

@app.route('/healthz', methods=['GET'])
def healthz():
    return jsonify({"status": "healthy"}), 200

@app.route('/readyz', methods=['GET'])
def readyz():
    return jsonify({"status": "ready"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)