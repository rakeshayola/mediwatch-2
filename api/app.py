from fastapi import FastAPI
from pydantic import BaseModel, Field
import pandas as pd
import os
import joblib
import mlflow.pyfunc
from common.config_loader import ConfigLoader
from common.utils import init_logger
from common.utils import get_valid_mlflow_urls


logger = init_logger(__name__)
app = FastAPI()

#Load from environment variables
MODEL_NAME = os.getenv("MODEL_NAME")
MODEL_VERSION = os.getenv("MODEL_VERSION")
if not MODEL_NAME or not MODEL_VERSION:
    raise EnvironmentError("Both MODEL_NAME and MODEL_VERSION must be set as environment variables.")

# Load config
loader = ConfigLoader()
config = loader.get()

# Try to load model from MLflow registry first
model = None
try:
    logger.info("Attempting to load model from MLflow registry...")
    mlflow.set_tracking_uri(get_valid_mlflow_urls())  
    model = mlflow.pyfunc.load_model(f"models:/{MODEL_NAME}/{MODEL_VERSION}")
    logger.info("Model loaded from MLflow registry.")
except Exception as e:
    logger.error(f"Failed to load model from MLflow registry: {e}")
    # stop the application if model loading fails
    raise RuntimeError(f"Model loading failed: {e}")

class InputData(BaseModel):
    time_in_hospital: int
    number_outpatient: int
    number_emergency: int
    number_inpatient: int
    diag_value: int
    race_AfricanAmerican: bool
    race_Asian: bool
    race_Caucasian: bool
    race_Hispanic: bool
    race_Other: bool
    gender_Female: bool
    gender_Male: bool
    age_0_10: bool 
    age_10_20: bool 
    age_20_30: bool 
    age_30_40: bool 
    age_40_50: bool 
    age_50_60: bool 
    age_60_70: bool 
    age_70_80: bool 
    age_80_90: bool 
    age_90_100: bool 
    change_Ch: bool
    change_No: bool
    diabetesMed_No: bool
    diabetesMed_Yes: bool


@app.post("/predict")
def predict(input: InputData):
    # Step 1: Convert input to dict
    raw_data = input.dict()

    # Step 2: Rename fields like age_40_50 → age__40_50_
    formatted_data = {}
    for k, v in raw_data.items():
        # Match MLflow schema: add double underscores and trailing underscores for age fields
        if k.startswith("age_"):
            age_range = k.replace("age_", "")
            formatted_key = f"age__{age_range}_"
        else:
            formatted_key = k
        formatted_data[formatted_key] = float(v)

    # Step 3: Convert to DataFrame
    df = pd.DataFrame([formatted_data], dtype='float64')

    logger.info(f"Formatted input data: {df.to_dict(orient='records')}")

    # Step 4: Predict
    pred = model.predict(df)

    pred_list = pred.tolist()

    # Step 5: Map the predicted numeric value to a human-readable summary.
    # Based on the logic: {'<30': 1, '>30': 2, 'NO': 0, 'No': 0}
    # We map:
    # 1.0 => "<30 days readmission"
    # 2.0 => ">30 days readmission"
    # 0.0 => "No readmission"
    summary_map = {
        1.0: "<30 days readmission",
        2.0: ">30 days readmission",
        0.0: "No readmission"
    }
    summary = [summary_map.get(p, "Unknown") for p in pred_list]
    
    # Return both the numeric prediction and the summary.
    return {"prediction": pred_list, "summary": summary}





@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": model is not None}
@app.get("/config")
def get_config():
    return config.__dict__
@app.get("/model_info")
def get_model_info():
    if model:
        return {
            "model_name": MODEL_NAME,
            "model_version": MODEL_VERSION,
            "model_loaded": True
        }
    else:
        return {"model_loaded": False, "error": "Model not loaded"}
@app.get("/")
def root():
    return {"message": "Welcome to the model prediction API. Use /predict to make predictions."}

@app.on_event("startup")
def startup_event():
    logger.info("Starting up the FastAPI application.")
    if model:
        logger.info("Model is loaded and ready for predictions.")
    else:
        logger.error("Model failed to load during startup.")
@app.on_event("shutdown")
def shutdown_event():
    logger.info("Shutting down the FastAPI application.")
    # Here you can add any cleanup code if necessary
    if model:
        logger.info("Model is still loaded at shutdown.")
    else:
        logger.warning("Model was not loaded at shutdown.")

# This is the main entry point for the FastAPI application.
        