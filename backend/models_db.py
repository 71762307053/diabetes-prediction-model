from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="patient") # 'patient' or 'doctor'
    
    profile = relationship("PatientProfile", back_populates="user", uselist=False)
    predictions = relationship("PredictionHistory", back_populates="user")

class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    full_name = Column(String)
    age = Column(Float)
    
    user = relationship("User", back_populates="profile")

class PredictionHistory(Base):
    __tablename__ = "prediction_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Inputs
    Pregnancies = Column(Float)
    Glucose = Column(Float)
    BloodPressure = Column(Float)
    SkinThickness = Column(Float)
    Insulin = Column(Float)
    BMI = Column(Float)
    DiabetesPedigreeFunction = Column(Float)
    Age = Column(Float)
    HbA1c = Column(Float)
    Cholesterol = Column(Float)
    ExerciseFrequency = Column(Float)
    DietHabits = Column(Float)
    SmokingStatus = Column(Float)
    AlcoholConsumption = Column(Float)
    SleepDuration = Column(Float)
    ParentDiabetesHistory = Column(Float)
    GeneticRiskScore = Column(Float)
    
    # Outputs
    prediction_result = Column(Integer)
    probability = Column(String)
    risk_level = Column(String)
    
    user = relationship("User", back_populates="predictions")
