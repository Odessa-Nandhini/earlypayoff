# api_server.py

import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS

# Import the necessary preprocessing logic
from preprocessing import preprocess_data

# --- CONFIGURATION ---
MODEL_FILENAME = 'early_payoff_predictor.joblib'
MODEL_PATH = os.path.join(os.path.dirname(__file__), MODEL_FILENAME)
# ---------------------

app = Flask(__name__)
CORS(app) 

# Load the model only once when the server starts
model = None
try:
    print(f"Attempting to load model from '{MODEL_PATH}' ...")
    model = joblib.load(MODEL_PATH)
    print(f"Model loaded successfully: type={type(model).__name__}")
except FileNotFoundError:
    print(f"ERROR: Model file not found at '{MODEL_PATH}'.")
except Exception as e:
    print(f"ERROR: Unexpected issue loading model: {e}")

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None
    })

@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500
    payload = request.get_json(force=True)
    # Allow single record or list of records
    records = payload if isinstance(payload, list) else [payload]
    df = pd.DataFrame(records)
    try:
        X = preprocess_data(df, is_training=False)
        if hasattr(model, 'predict_proba'):
            probs = model.predict_proba(X)[:, 1]
            return jsonify({'probabilities': probs.tolist()})
        else:
            preds = model.predict(X)
            return jsonify({'predictions': preds.tolist()})
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {e}'}), 400

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)