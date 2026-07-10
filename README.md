# Diabetes Prediction Model

This project contains the Machine Learning pipeline to predict diabetes based on health metrics.

## Getting Started

1. **Install Dependencies**
   Make sure you have Python installed, then install the required libraries:
   ```bash
   pip install -r requirements.txt
   ```

2. **Download the Dataset**
   Download the **Pima Indians Diabetes Database** from Kaggle:
   [Kaggle Dataset Link](https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database)
   
   Save the downloaded file as `diabetes.csv` in the root directory of this project.

3. **Train the Model**
   Run the training script to preprocess the data, train the model, evaluate its accuracy, and save it:
   ```bash
   python train.py
   ```

   The script will output the accuracy and create a `models/` directory containing `diabetes_model.pkl` and `scaler.pkl`.

## Next Steps
Once the model is successfully training, we can proceed to build the AI assistant and the Web Application.
