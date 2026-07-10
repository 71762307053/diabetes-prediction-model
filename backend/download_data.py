import pandas as pd
from sklearn.datasets import fetch_openml

def download_and_prepare_data():
    print("Fetching the Pima Indians Diabetes dataset from OpenML...")
    try:
        # Fetch the dataset
        diabetes = fetch_openml(name='diabetes', version=1, as_frame=True, parser='auto')
        df = diabetes.frame
        
        # Rename columns to match what the Kaggle dataset uses and our script expects
        df.columns = [
            "Pregnancies", 
            "Glucose", 
            "BloodPressure", 
            "SkinThickness", 
            "Insulin", 
            "BMI", 
            "DiabetesPedigreeFunction", 
            "Age", 
            "Outcome"
        ]
        
        # Convert Outcome from 'tested_positive'/'tested_negative' to 1/0
        df['Outcome'] = df['Outcome'].map({'tested_positive': 1, 'tested_negative': 0})
        
        # Save to CSV
        df.to_csv('diabetes.csv', index=False)
        print("Dataset downloaded and saved as 'diabetes.csv' successfully!")
        
    except Exception as e:
        print(f"Error fetching the dataset: {e}")

if __name__ == "__main__":
    download_and_prepare_data()
