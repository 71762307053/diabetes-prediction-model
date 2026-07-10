import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def load_and_preprocess_data(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset not found at '{file_path}'. Please run augment_data.py first.")
    
    data = pd.read_csv(file_path)
    print(f"Dataset loaded successfully. Shape: {data.shape}")
    
    # Replace invalid 0 values with NaN for specific columns
    columns_with_invalid_zeros = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
    for col in columns_with_invalid_zeros:
        if col in data.columns:
            data[col] = data[col].replace(0, np.nan)
        
    # Fill NaN values with the mean of their respective columns
    data.fillna(data.mean(), inplace=True)
    print("Data preprocessing completed: Invalid zero values handled.")
    
    return data

def main():
    file_path = "diabetes_augmented.csv"
    
    try:
        # 1. Load and Preprocess Data
        data = load_and_preprocess_data(file_path)
        
        # 2. Split Features and Target
        X = data.drop("Outcome", axis=1)
        y = data["Outcome"]
        
        # 3. Train-Test Split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        print(f"Data split into training ({len(X_train)} samples) and testing ({len(X_test)} samples) sets.")
        
        # 4. Feature Scaling
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        print("Features scaled using StandardScaler.")
        
        # 5. Define Models
        models = {
            "Logistic Regression": LogisticRegression(max_iter=500),
            "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "SVM": SVC(probability=True, random_state=42),
            "XGBoost": XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42)
        }
        
        best_model = None
        best_accuracy = 0.0
        best_model_name = ""
        
        # 6. Train and Evaluate Models
        print("\n--- Model Evaluation ---")
        for name, model in models.items():
            print(f"Training {name}...")
            model.fit(X_train_scaled, y_train)
            predictions = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, predictions)
            print(f"{name} Accuracy: {accuracy * 100:.2f}%\n")
            
            if accuracy > best_accuracy:
                best_accuracy = accuracy
                best_model = model
                best_model_name = name
                
        print(f"\nBest Model: {best_model_name} with Accuracy: {best_accuracy * 100:.2f}%")
        
        # 7. Save the Best Model and Scaler
        os.makedirs("models", exist_ok=True)
        joblib.dump(best_model, "models/diabetes_model.pkl")
        joblib.dump(scaler, "models/scaler.pkl")
        print("\nBest model and scaler saved successfully to the 'models/' directory.")
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
