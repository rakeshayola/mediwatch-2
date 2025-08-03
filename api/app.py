#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.

"""
FastAPI MLflow Model Serving API
--------------------------------
This API serves ML models from the MLflow Model Registry.
It supports:
    - Predicting outcomes using the active model
    - Switching between different MLflow model versions
    - Listing available model versions
    - Saving and retrieving user input history
    - Clearing historical records
"""

import os
import pandas as pd
import mlflow.pyfunc
from threading import Lock
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from common.config_loader import ConfigLoader
from common.utils import init_logger, get_valid_mlflow_urls

# ----------------------------
# Initialization
# ----------------------------
logger = init_logger(__name__)
app = FastAPI(title="Model Prediction API", version="1.0")

# Load required environment variables
MODEL_NAME = os.getenv("MODEL_NAME")
MODEL_VERSION = os.getenv("MODEL_VERSION")

if not MODEL_NAME or not MODEL_VERSION:
    raise EnvironmentError("Both MODEL_NAME and MODEL_VERSION must be set as environment variables.")

# Load application config
loader = ConfigLoader()
config = loader.get()

# File path for saving user input data
SAVE_DIR = config.data_path
CSV_FILE = os.path.join(SAVE_DIR, config.user_input_file)
os.makedirs(SAVE_DIR, exist_ok=True)  # Ensure directory exists

# ----------------------------
# Model Loading
# ----------------------------
def load_model_version(version: str):
    """
    Load a model from the MLflow registry for a given version.
    Returns:
        mlflow.pyfunc.PyFuncModel or None if load fails.
    """
    try:
        mlflow.set_tracking_uri(get_valid_mlflow_urls())
        loaded_model = mlflow.pyfunc.load_model(f"models:/{MODEL_NAME}/{version}")
        logger.info(f"Model version {version} loaded successfully.")
        return loaded_model
    except Exception as e:
        logger.error(f"Error loading model version {version}: {e}")
        return None

# Load initial model at startup
model = load_model_version(MODEL_VERSION)
if not model:
    raise RuntimeError(f"Model loading failed for version {MODEL_VERSION}")

# Thread-safe storage for current model
current_model = {"version": MODEL_VERSION, "model": model}
model_lock = Lock()

# ----------------------------
# Pydantic Schema
# ----------------------------
class InputData(BaseModel):
    """Schema for model input data."""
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
    diag_circulatory: float
    diag_respiratory: float
    diag_digestive: float
    diag_diabetes: float
    diag_injury: float
    diag_musculoskeletal: float
    diag_genitourinary: float
    diag_neoplasms: float
    diag_other: float

# ----------------------------
# Helper Functions
# ----------------------------
def format_input_data(raw_data: dict) -> dict:
    """
    Format incoming JSON keys to match the MLflow model's expected feature schema.
    Example:
        age_40_50 -> age__40_50_
    """
    formatted_data = {}
    for k, v in raw_data.items():
        if k.startswith("age_"):
            age_range = k.replace("age_", "")
            formatted_key = f"age__{age_range}_"
        else:
            formatted_key = k
        formatted_data[formatted_key] = float(v)
    return formatted_data

def save_to_csv(data: dict):
    """Append a record to the CSV file."""
    df = pd.DataFrame([data])
    if not os.path.exists(CSV_FILE):
        df.to_csv(CSV_FILE, index=False)
    else:
        df.to_csv(CSV_FILE, mode="a", header=False, index=False)

# ----------------------------
# API Endpoints
# ----------------------------

@app.get("/")
def root():
    """Root endpoint with welcome message."""
    return {"message": "Welcome to the model prediction API. Use /predict to make predictions."}

@app.get("/health")
def health_check():
    """Check if model is loaded and API is healthy."""
    return {"status": "ok", "model_loaded": current_model["model"] is not None}

@app.get("/config")
def get_config():
    """Return current API configuration."""
    return config.__dict__

@app.get("/model_info")
def get_model_info():
    """Return current model metadata."""
    return {
        "model_name": MODEL_NAME,
        "model_version": current_model["version"],
        "model_loaded": current_model["model"] is not None
    }

@app.get("/model_versions")
def list_model_versions():
    """List all available versions for the active model from MLflow."""
    try:
        mlflow.set_tracking_uri(get_valid_mlflow_urls())
        client = mlflow.tracking.MlflowClient()
        versions = client.get_latest_versions(MODEL_NAME)
        return {
            "model_name": MODEL_NAME,
            "available_versions": [v.version for v in versions]
        }
    except Exception as e:
        logger.error(f"Failed to fetch model versions: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/set_model_version")
def set_model_version(version: str = Query(..., description="Version number to activate")):
    """Switch to a different model version at runtime."""
    with model_lock:
        loaded_model = load_model_version(version)
        if loaded_model is None:
            return JSONResponse(status_code=400, content={"error": f"Failed to load model version {version}"})
        
        old_version = current_model["version"]
        current_model["version"] = version
        current_model["model"] = loaded_model
        logger.info(f"Switched model from version {old_version} to {version}")
        return {"status": "success", "active_version": version}

@app.post("/predict")
def predict(input: InputData):
    """
    Make a prediction using the active model.
    Returns prediction value and a human-readable summary.
    """
    # Step 1: Format data
    formatted_data = format_input_data(input.dict())
    df = pd.DataFrame([formatted_data], dtype='float64')
    logger.info(f"Formatted input data: {df.to_dict(orient='records')}")

    # Step 2: Predict
    with model_lock:
        active_model = current_model["model"]
    pred = active_model.predict(df)

    # Step 3: Map predictions to summaries
    summary_map = {
        1.0: "<30 days readmission - Possible inappropriate treatment.",
        2.0: ">30 days readmission - May indicate underlying patient condition.",
        0.0: "No readmission"
    }
    predictions = pred.tolist()
    summaries = [summary_map.get(p, "Unknown") for p in predictions]

    return {"prediction": predictions, "summary": summaries}

@app.post("/save_form")
def save_form_data(payload: dict):
    """Save incoming form data to CSV."""
    try:
        save_to_csv(payload)
        return {"status": "success", "message": "Data saved successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/historic_data")
def get_historic_data(n: int = Query(None, description="Number of most recent records to return (optional)")):
    """Retrieve historical data from CSV."""
    if not os.path.exists(CSV_FILE):
        return JSONResponse(status_code=404, content={"status": "error", "message": "No historical data found."})
    try:
        df = pd.read_csv(CSV_FILE)
        total_records = len(df)
        if n is not None:
            if n <= 0:
                return JSONResponse(status_code=400, content={"status": "error", "message": "n must be positive."})
            df = df.tail(n)
        return {
            "status": "success",
            "total_records": total_records,
            "returned_records": len(df),
            "data": df.to_dict(orient="records")
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

@app.delete("/clear_history")
def clear_history(n: int = Query(None, description="Number of recent records to delete")):
    """Clear historical records (all or last n)."""
    if not os.path.exists(CSV_FILE):
        return JSONResponse(status_code=404, content={"error": "No history file found."})
    try:
        df = pd.read_csv(CSV_FILE)
        if n is None:
            df.iloc[0:0].to_csv(CSV_FILE, index=False)
            return {"status": "success", "message": "All records cleared."}
        elif 0 < n < len(df):
            df = df[:-n]
            df.to_csv(CSV_FILE, index=False)
            return {"status": "success", "message": f"Last {n} records cleared."}
        else:
            return {"status": "error", "message": f"Cannot remove {n} records from {len(df)} available."}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
