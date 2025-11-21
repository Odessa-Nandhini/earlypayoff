# train_model.py

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import xgboost as xgb
import joblib

# Import custom preprocessing functions
from preprocessing import preprocess_data, load_and_merge_data 

# --- CONFIGURATION ---
MODEL_FILENAME = 'early_payoff_predictor.joblib'
FEATURE_LIST_FILENAME = 'trained_features.txt'
TEST_SIZE = 0.25
RANDOM_STATE = 42
# ---------------------

def train_and_save_model():
    print("--- 1. Loading and Preprocessing Data ---")
    
    # 1. Load Data (Using the real data loader)
    raw_data, y = load_and_merge_data(is_training=True)
    print(f"Sample data loaded. Early Payoff Rate: {y.mean():.2%}")
    
    # 2. Preprocess features (X)
    X = preprocess_data(raw_data, is_training=True)
    
    # 3. Save the final list of features! 
    trained_features = list(X.columns)
    with open(FEATURE_LIST_FILENAME, 'w') as f:
        for item in trained_features:
            f.write(f"{item}\n")
    print(f"Saved {len(trained_features)} feature names to {FEATURE_LIST_FILENAME}")
    
    # 4. Split Data (Note: This will fail on 7 rows, but is required for structure)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )
    
    # WARN: Since you only have 7 rows, test_size=0.25 means 1-2 rows in test set.
    # The model training will proceed but the evaluation (AUC) will not be meaningful.
    print("\n--- 2. Training XGBoost Model ---")
    xgb_model = xgb.XGBClassifier(
        objective='binary:logistic', n_estimators=100, learning_rate=0.1, max_depth=3, 
        use_label_encoder=False, eval_metric='logloss', random_state=RANDOM_STATE
    )

    xgb_model.fit(X_train, y_train)
    print("XGBoost Training Complete.")

    # 3. Evaluate and Save
    # AUC score will be unreliable due to tiny dataset
    xgb_proba = xgb_model.predict_proba(X_test)[:, 1]
    auc_score = roc_auc_score(y_test, xgb_proba)
    print(f"Model AUC-ROC Score on tiny set: {auc_score:.4f}")
    
    joblib.dump(xgb_model, MODEL_FILENAME)
    print(f"\n--- Model saved successfully as {MODEL_FILENAME} ---")

if __name__ == "__main__":
    train_and_save_model()