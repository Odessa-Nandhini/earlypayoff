# preprocessing.py

import pandas as pd
import numpy as np
import os

# --- CONFIGURATION ---
FEATURE_LIST_FILENAME = 'trained_features.txt'
# ---------------------

def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Creates derived features like rate spread and income ratios."""
    
    # 1. Rate Spread (Crucial for prepayment modeling)
    if 'origination_rate' in df.columns and 'market_rate' in df.columns:
        df['rate_spread'] = df['origination_rate'] - df['market_rate']
    
    # 2. Income-to-Debt Ratio proxy
    if 'annual_income' in df.columns and 'DTI' in df.columns:
        df['income_to_dti'] = df['annual_income'] / (df['DTI'] * 100000 + 1)

    return df

def get_trained_features():
    """Loads the list of features used during model training."""
    try:
        with open(FEATURE_LIST_FILENAME, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        return None

def preprocess_data(df: pd.DataFrame, is_training: bool = True) -> pd.DataFrame:
    """Cleans, engineers, and prepares the data for the model."""
    
    df = create_features(df.copy())
    
    # Define categorical features for One-Hot Encoding
    categorical_features = ['loan_type', 'state']
    df_encoded = pd.get_dummies(df, columns=categorical_features, drop_first=True)
        
    columns_to_drop = [
        'contract_id', 'customer_id', 'origination_rate', 'market_rate', 
        # Drop the source columns used to create the target:
        'maturity_date', 'actual_payoff_date', 'time_difference'
    ]
    if is_training:
        columns_to_drop.append('paid_early')
        
    X = df_encoded.drop(columns=columns_to_drop, axis=1, errors='ignore')

    if not is_training:
        trained_features = get_trained_features()
        if trained_features:
            # Align columns of new data (X) to the training features.
            X = X.reindex(columns=trained_features, fill_value=0)

    return X

def load_and_merge_data(is_training=True):
    """Loads the contract and customer data and creates the target variable."""
    
    # Load the actual data files
    contracts_df = pd.read_csv('contract_table.csv')
    customers_df = pd.read_csv('customer_table.csv')
    
    # Merge tables on the common key
    raw_data = pd.merge(contracts_df, customers_df, on='customer_id', how='left')
    
    if is_training:
        # Convert date columns to datetime objects
        raw_data['maturity_date'] = pd.to_datetime(raw_data['maturity_date'], errors='coerce')
        raw_data['actual_payoff_date'] = pd.to_datetime(raw_data['actual_payoff_date'], errors='coerce')

        # Calculate the difference in days
        raw_data['time_difference'] = (raw_data['maturity_date'] - raw_data['actual_payoff_date']).dt.days

        # Define the threshold for "early" (e.g., paid off 90 days or more before maturity)
        EARLY_THRESHOLD = 90
        
        # Fill NA time_difference with a large negative number (for loans still active)
        raw_data['time_difference'] = raw_data['time_difference'].fillna(-9999) 

        # Create the binary target variable 'paid_early'
        raw_data['paid_early'] = (raw_data['time_difference'] >= EARLY_THRESHOLD).astype(int)

        return raw_data, raw_data['paid_early']
    else:
        # For prediction, we return the raw data frame
        return raw_data