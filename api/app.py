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
    diag_circulatory:  float
    diag_respiratory : float
    diag_digestive: float
    diag_diabetes: float
    diag_injury: float
    diag_musculoskeletal: float
    diag_genitourinary: float
    diag_neoplasms: float
    diag_other: float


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
    # Step 5: Map prediction to summary
    pred_list = pred.tolist()
    summary_map = {
        1.0: "<30 days readmission, A readmission in less than 30 days (this situation is not good, because maybe your treatment was not appropriate)",
        2.0: ">30 days readmission, A readmission in more than 30 days (this one is not so good as well the last one, however, the reason can be the state of the patient",
        0.0: "No readmission"
    }
    summary = [summary_map.get(p, "Unknown") for p in pred_list]

    # Step 6: Return results
    return {
        "prediction": pred_list,
        "summary": summary,
    }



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



# This is the main entry point for the FastAPI application.
        