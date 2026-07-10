import sys
from datetime import datetime
from report_generator import generate_medical_report

class DummyProfile:
    def __init__(self, full_name, age):
        self.full_name = full_name
        self.age = age

class DummyPrediction:
    def __init__(self):
        self.id = 999
        self.timestamp = datetime.now()
        self.prediction_result = 1
        self.risk_level = "High Risk"
        self.probability = "85.4%"
        self.Age = 45
        self.Glucose = 150
        self.BloodPressure = 130
        self.BMI = 28.5
        self.HbA1c = 7.1
        self.Cholesterol = 220

try:
    profile = DummyProfile("John Doe", 45)
    prediction = DummyPrediction()
    report_path = generate_medical_report(prediction, profile)
    print(f"Report successfully generated at: {report_path}")
except Exception as e:
    print(f"Error generating report: {e}")
    sys.exit(1)
