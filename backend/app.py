from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
import joblib
import numpy as np
import os
import shap
from sqlalchemy.orm import Session
from database import engine, get_db, Base
from models_db import User, PatientProfile, PredictionHistory
import auth
from jose import JWTError, jwt
import report_generator
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

from fastapi.middleware.cors import CORSMiddleware

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Diabetes Prediction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set this to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Load models safely
MODEL_PATH = "models/diabetes_model.pkl"
SCALER_PATH = "models/scaler.pkl"

if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
else:
    model = None
    scaler = None
    print("Warning: Model or scaler not found. Ensure you have run train.py first.")

# --- Pydantic Models ---
class UserCreate(BaseModel):
    email: str
    password: str

class PatientData(BaseModel):
    Pregnancies: float
    Glucose: float
    BloodPressure: float
    SkinThickness: float
    Insulin: float
    BMI: float
    DiabetesPedigreeFunction: float
    Age: float
    HbA1c: float
    Cholesterol: float
    ExerciseFrequency: float
    DietHabits: float
    SmokingStatus: float
    AlcoholConsumption: float
    SleepDuration: float
    ParentDiabetesHistory: float
    GeneticRiskScore: float

class PatientProfileUpdate(BaseModel):
    full_name: str
    age: float

# --- Authentication ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = auth.get_password_hash(user.password)
    new_user = User(email=user.email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully"}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- Profile ---
@app.get("/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    if not current_user.profile:
        return {"message": "Profile not created yet"}
    return {"full_name": current_user.profile.full_name, "age": current_user.profile.age}

@app.put("/profile")
def update_profile(profile_data: PatientProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.profile:
        new_profile = PatientProfile(user_id=current_user.id, full_name=profile_data.full_name, age=profile_data.age)
        db.add(new_profile)
    else:
        current_user.profile.full_name = profile_data.full_name
        current_user.profile.age = profile_data.age
    db.commit()
    return {"message": "Profile updated successfully"}

# --- Prediction ---
@app.get("/")
def read_root():
    if not os.path.exists("static/index.html"):
        return {"message": "index.html not found. Ensure frontend files are created."}
    return FileResponse("static/index.html")

@app.post("/predict")
def predict_diabetes(data: PatientData, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if model is None or scaler is None:
        raise HTTPException(status_code=500, detail="Model or Scaler not loaded on server.")
    
    input_features = np.array([[
        data.Pregnancies, data.Glucose, data.BloodPressure, data.SkinThickness,
        data.Insulin, data.BMI, data.DiabetesPedigreeFunction, data.Age,
        data.HbA1c, data.Cholesterol, data.ExerciseFrequency, data.DietHabits,
        data.SmokingStatus, data.AlcoholConsumption, data.SleepDuration,
        data.ParentDiabetesHistory, data.GeneticRiskScore
    ]])
    
    try:
        scaled_features = scaler.transform(input_features)
        prediction = model.predict(scaled_features)
        probability = model.predict_proba(scaled_features)[0][1]
        
        feature_names = [
            "Pregnancies", "Glucose", "Blood Pressure", "Skin Thickness", 
            "Insulin", "BMI", "Diabetes Pedigree", "Age", "HbA1c", "Cholesterol",
            "Exercise Frequency", "Diet Habits", "Smoking Status", "Alcohol Consumption",
            "Sleep Duration", "Parent Diabetes History", "Genetic Risk Score"
        ]
        
        if type(model).__name__ in ['RandomForestClassifier', 'XGBClassifier']:
            explainer = shap.TreeExplainer(model)
            shap_values_raw = explainer.shap_values(scaled_features)
            if isinstance(shap_values_raw, list):
                shap_values = shap_values_raw[1][0]
            else:
                shap_values = shap_values_raw[0]
        else:
            background = np.zeros((1, len(feature_names)))
            explainer = shap.LinearExplainer(model, background)
            shap_values = explainer.shap_values(scaled_features)[0]
            
        contributions = [{"feature": name, "value": float(val)} for name, val in zip(feature_names, shap_values)]
        contributions.sort(key=lambda x: abs(x["value"]), reverse=True)
        
        reasons = []
        for factor in contributions[:3]:
            direction = "increased" if factor["value"] > 0 else "decreased"
            reasons.append(f"Your {factor['feature']} levels {direction} the overall risk prediction.")
        
        result = int(prediction[0])
        risk_level = "High Risk" if result == 1 else "Low Risk"
        
        # Save to history
        history_entry = PredictionHistory(
            user_id=current_user.id,
            Pregnancies=data.Pregnancies, Glucose=data.Glucose, BloodPressure=data.BloodPressure,
            SkinThickness=data.SkinThickness, Insulin=data.Insulin, BMI=data.BMI,
            DiabetesPedigreeFunction=data.DiabetesPedigreeFunction, Age=data.Age,
            HbA1c=data.HbA1c, Cholesterol=data.Cholesterol, ExerciseFrequency=data.ExerciseFrequency,
            DietHabits=data.DietHabits, SmokingStatus=data.SmokingStatus, AlcoholConsumption=data.AlcoholConsumption,
            SleepDuration=data.SleepDuration, ParentDiabetesHistory=data.ParentDiabetesHistory, GeneticRiskScore=data.GeneticRiskScore,
            prediction_result=result, probability=f"{probability:.2%}", risk_level=risk_level
        )
        db.add(history_entry)
        db.commit()
        
        return {
            "prediction": result,
            "risk_level": risk_level,
            "probability": f"{probability:.2%}",
            "reasons": reasons,
            "prediction_id": history_entry.id
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/report/{prediction_id}")
def get_prediction_report(prediction_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prediction = db.query(PredictionHistory).filter(PredictionHistory.id == prediction_id, PredictionHistory.user_id == current_user.id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found or not authorized")
        
    report_path = report_generator.generate_medical_report(prediction, current_user.profile)
    
    return FileResponse(path=report_path, filename=f"Diabetes_Risk_Report_{prediction_id}.pdf", media_type='application/pdf')

class ChatMessage(BaseModel):
    message: str

@app.post("/assistant/chat")
def chat_with_assistant(chat_input: ChatMessage, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Get latest prediction
    latest_prediction = db.query(PredictionHistory).filter(PredictionHistory.user_id == current_user.id).order_by(PredictionHistory.timestamp.desc()).first()
    
    context_str = "No recent prediction found."
    if latest_prediction:
        context_str = (f"Latest prediction result: {latest_prediction.risk_level} "
                       f"(Probability: {latest_prediction.probability}). "
                       f"Key metrics: Glucose={latest_prediction.Glucose}, BMI={latest_prediction.BMI}, BloodPressure={latest_prediction.BloodPressure}.")
        
    system_prompt = (
        "You are a helpful, professional, and empathetic AI Health Assistant. "
        "You provide personalized health advice based on the user's latest diabetes risk prediction. "
        "Context of the user's latest health assessment: {context} \\n"
        "Disclaimer: Always remind the user to consult a doctor for professional medical advice. "
    )
    
    try:
        # Requires OPENAI_API_KEY in environment or .env file
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("user", "{input}")
        ])
        
        chain = prompt | llm
        response = chain.invoke({"context": context_str, "input": chat_input.message})
        
        return {"response": response.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating AI response: {str(e)}. (Did you set OPENAI_API_KEY?)")

