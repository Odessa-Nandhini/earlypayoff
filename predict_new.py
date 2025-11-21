# predict_new.py

import pandas as pd
import joblib
import numpy as np

# Import custom preprocessing functions
from preprocessing import preprocess_data, load_and_merge_data 

# --- CONFIGURATION ---
MODEL_FILENAME = 'early_payoff_predictor.joblib'
# ---------------------

def score_contracts():
    print("--- 1. Loading Model and Data ---")
    
    # Load the trained model
    try:
        model = joblib.load(MODEL_FILENAME)
    except FileNotFoundError:
        print(f"Error: Model file '{MODEL_FILENAME}' not found. Run train_model.py first.")
        return
    
    # Load ALL Contracts (We score them all, even though they were used for training)
    new_data = load_and_merge_data(is_training=False)
    
    # 2. Preprocess the Data (Uses the saved feature list internally)
    X_new = preprocess_data(new_data, is_training=False)
    
    print(f"Scoring {len(new_data)} contracts...")
    
    print("\n--- 3. Generating Early Payoff Probabilities ---")
    
    # Predict probabilities (P(class=1) -> Early Payoff)
    probabilities = model.predict_proba(X_new)[:, 1]
    
    # 4. Final Output
    new_data['Prob_Early_Payoff'] = probabilities.round(4)
    
    # Display results
    results_output = new_data[['contract_id', 'origination_rate', 'market_rate', 'credit_score', 'loan_amount', 'Prob_Early_Payoff']]
    
    print("\nScoring Complete. All Contracts with Predicted Probabilities:")
    print(results_output.sort_values(by='Prob_Early_Payoff', ascending=False))
    
    # Save the results
    results_output.to_csv('contract_predictions.csv', index=False)
    print("\nPredictions saved to contract_predictions.csv")

if __name__ == "__main__":
    score_contracts()