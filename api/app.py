from fastapi import APIRouter, Request, FastAPI, Query
from pydantic import BaseModel, Field
import pandas as pd
import os
import joblib
import mlflow.pyfunc
from common.config_loader import ConfigLoader
from common.utils import init_logger
from common.utils import get_valid_mlflow_urls
import pandas as pd
import os
from fastapi.responses import JSONResponse
from threading import Lock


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

# Global state for current model
current_model = {"version": MODEL_VERSION, "model": model}
model_lock = Lock()

# Define the directory to save input data
SAVE_DIR = config.data_path
CSV_FILE = os.path.join(SAVE_DIR, config.user_input_file )
#os.makedirs(SAVE_DIR, exist_ok=True)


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


def load_model_version(version: str):
    try:
        mlflow.set_tracking_uri(get_valid_mlflow_urls())
        loaded_model = mlflow.pyfunc.load_model(f"models:/{MODEL_NAME}/{version}")
        return loaded_model
    except Exception as e:
        logger.error(f"Error loading model version {version}: {e}")
        return None

@app.get("/model_versions")
def list_model_versions():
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
    with model_lock:
        loaded_model = load_model_version(version)
        if loaded_model is None:
            return JSONResponse(status_code=400, content={"error": f"Failed to load model version {version}"})
        
        current_model["version"] = version
        current_model["model"] = loaded_model
        logger.info(f"Switched to model version {version}")
        return {"status": "success", "active_version": version}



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
    with model_lock:
        active_model = current_model["model"]
    pred = active_model.predict(df)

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


@app.post("/save_form")
async def save_form_data(payload: dict):
    try:
        df = pd.DataFrame([payload])
        if not os.path.exists(CSV_FILE):
            df.to_csv(CSV_FILE, index=False)
        else:
            df.to_csv(CSV_FILE, mode="a", header=False, index=False)
        return {"status": "success", "message": "Data saved successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/historic_data")
def get_historic_data(n: int = Query(None, description="Number of most recent records to return (optional)")):
    if not os.path.exists(CSV_FILE):
        return JSONResponse(
            status_code=404,
            content={"status": "error", "message": "No historical data found."}
        )

    try:
        df = pd.read_csv(CSV_FILE)
        total_records = len(df)

        if n is not None:
            if n <= 0:
                return JSONResponse(
                    status_code=400,
                    content={"status": "error", "message": "n must be a positive integer."}
                )
            df = df.tail(n)  # keep last n rows

        return {
            "status": "success",
            "total_records": total_records,
            "returned_records": len(df),
            "data": df.to_dict(orient="records")
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": str(e)}
        )



@app.delete("/clear_history")
def clear_history(n: int = Query(None, description="Number of recent records to delete")):
    if not os.path.exists(CSV_FILE):
        return JSONResponse(status_code=404, content={"error": "No history file found."})
    try:
        df = pd.read_csv(CSV_FILE)

        if n is None:
            # Clear all
            df.iloc[0:0].to_csv(CSV_FILE, index=False)
            return {"status": "success", "message": "All records cleared."}
        elif 0 < n < len(df):
            df = df[:-n]  # keep all except last n
            df.to_csv(CSV_FILE, index=False)
            return {"status": "success", "message": f"Last {n} records cleared."}
        else:
            # If n >= total records or invalid
            return {"status": "error", "message": f"Cannot remove {n} records from {len(df)} available."}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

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
            "model_version": current_model["version"],
            "model_loaded": current_model["model"] is not None
        }
    else:
        return {"model_loaded": False, "error": "Model not loaded"}
@app.get("/")
def root():
    return {"message": "Welcome to the model prediction API. Use /predict to make predictions."}



# This is the main entry point for the FastAPI application.
        