import pandas as pd
import numpy as np

# Load original dataset
df = pd.read_csv('diabetes.csv')

np.random.seed(42)

# Generate synthetic features based somewhat on the Outcome to ensure models can learn
outcome = df['Outcome']

# HbA1c level: Normal is below 5.7, prediabetes is 5.7-6.4, diabetes is 6.5+
df['HbA1c'] = np.where(outcome == 1, 
                       np.random.normal(7.5, 1.5, len(df)), 
                       np.random.normal(5.2, 0.5, len(df)))
df['HbA1c'] = df['HbA1c'].clip(lower=4.0, upper=14.0).round(1)

# Cholesterol: Normal is < 200 mg/dL. Diabetics often have higher cholesterol
df['Cholesterol'] = np.where(outcome == 1, 
                             np.random.normal(220, 40, len(df)), 
                             np.random.normal(180, 30, len(df)))
df['Cholesterol'] = df['Cholesterol'].clip(lower=100, upper=400).round(0)

# Exercise frequency: Days per week
df['ExerciseFrequency'] = np.where(outcome == 1, 
                                   np.random.randint(0, 4, len(df)), 
                                   np.random.randint(1, 7, len(df)))

# Diet habits: Scale 1-10 (10 being very healthy)
df['DietHabits'] = np.where(outcome == 1, 
                            np.random.randint(1, 7, len(df)), 
                            np.random.randint(4, 11, len(df)))

# Smoking status: 0=Never, 1=Former, 2=Current
df['SmokingStatus'] = np.random.choice([0, 1, 2], size=len(df), p=[0.6, 0.2, 0.2])

# Alcohol consumption: Drinks per week
df['AlcoholConsumption'] = np.random.poisson(lam=2, size=len(df))

# Sleep duration: Hours per night
df['SleepDuration'] = np.where(outcome == 1, 
                               np.random.normal(6, 1.5, len(df)), 
                               np.random.normal(7.5, 1.0, len(df)))
df['SleepDuration'] = df['SleepDuration'].clip(lower=3.0, upper=12.0).round(1)

# Parent diabetes history: 0=No, 1=Yes
df['ParentDiabetesHistory'] = np.where(outcome == 1, 
                                       np.random.choice([0, 1], size=len(df), p=[0.2, 0.8]), 
                                       np.random.choice([0, 1], size=len(df), p=[0.7, 0.3]))

# Genetic risk score: Scale 0-100
df['GeneticRiskScore'] = np.where(outcome == 1, 
                                  np.random.normal(70, 15, len(df)), 
                                  np.random.normal(30, 15, len(df)))
df['GeneticRiskScore'] = df['GeneticRiskScore'].clip(lower=0, upper=100).round(1)

# Save augmented dataset
df.to_csv('diabetes_augmented.csv', index=False)
print("Augmented data saved to diabetes_augmented.csv")
