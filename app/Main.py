import os
import json
import yaml
from flask import Flask, jsonify
from azure.storage.blob import BlobServiceClient
from flask_caching import Cache
from flask import render_template

app = Flask(__name__)

# Configuration du Cache TTL 60s [cite: 42]
app.config.from_mapping({"CACHE_TYPE": "SimpleCache", "CACHE_DEFAULT_TIMEOUT": 60})
cache = Cache(app)

# Configuration Azure (Secrets gérés via variables d'env) [cite: 72, 104]
CONNECTION_STRING = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
CONTAINER_NAME = "content"

def get_parsed_data(blob_name):
    """Télécharge et parse le fichier selon son extension """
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

# Endpoints API [cite: 30, 31]
@app.route('/api/events', methods=['GET'])
@cache.cached()
def get_events():
    data = get_parsed_data("events.json") # ou events.yaml 
    return jsonify({"items": data or []}), 200 [cite: 142]

@app.route('/api/news', methods=['GET'])
@cache.cached()
def get_news():
    data = get_parsed_data("news.json")
    return jsonify({"items": data or []}), 200

@app.route('/api/faq', methods=['GET'])
@cache.cached()
def get_faq():
    data = get_parsed_data("faq.yaml")
    return jsonify({"items": data or []}), 200

# Healthchecks pour Kubernetes [cite: 38, 40, 75]
@app.route('/healthz', methods=['GET'])
def healthz():
    return jsonify({"status": "healthy"}), 200 [cite: 131, 133]

@app.route('/readyz', methods=['GET'])
def readyz():
    # Ici, on pourrait tester la connexion à Azure pour être précis
    return jsonify({"status": "ready"}), 200 [cite: 131]

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

@app.route('/')
def index():
    """Affiche l'interface web minimale"""
    return render_template('index.html')

# Amélioration de tes routes API avec gestion d'erreur
@app.route('/api/events', methods=['GET'])
@cache.cached()
def get_events():
    data = get_parsed_data("events.json")
    if data is None:
        return jsonify({"error": "Data not found"}), 500 # Pour l'alerte Azure Monitor
    return jsonify({"items": data}), 200