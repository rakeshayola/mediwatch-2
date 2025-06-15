from fastapi import FastAPI
from pydantic import BaseModel, Field
import pandas as pd
import os
from common.config_loader import ConfigLoader
from common.utils import init_logger
import joblib

logger = init_logger(__name__)

# Your ingestion logic here
loader = ConfigLoader()
config = loader.get()
# Load the model configuration

file_path = os.path.join(config.output_path,config.model_file)
logger.info(f"Loading model from {file_path}")
if not os.path.exists(file_path):
    raise FileNotFoundError(f"Model file not found: {file_path}")

app = FastAPI()
model = joblib.load(file_path)


class InputData(BaseModel):
    time_in_hospital: int
    number_outpatient: int
    number_emergency: int
    number_inpatient: int
    diag_group: str
    diag_value: int
    race_AfricanAmerican: bool
    race_Asian: bool
    race_Caucasian: bool
    race_Hispanic: bool
    race_Other: bool
    gender_Female: bool
    gender_Male: bool
    age_0_10: bool = Field(..., alias="age_[0-10)")
    age_10_20: bool = Field(..., alias="age_[10-20)")
    age_20_30: bool = Field(..., alias="age_[20-30)")
    age_30_40: bool = Field(..., alias="age_[30-40)")
    age_40_50: bool = Field(..., alias="age_[40-50)")
    age_50_60: bool = Field(..., alias="age_[50-60)")
    age_60_70: bool = Field(..., alias="age_[60-70)")
    age_70_80: bool = Field(..., alias="age_[70-80)")
    age_80_90: bool = Field(..., alias="age_[80-90)")
    age_90_100: bool = Field(..., alias="age_[90-100)")
    change_Ch: bool
    change_No: bool
    diabetesMed_No: bool
    diabetesMed_Yes: bool

@app.post("/predict")
def predict(input: InputData):
    data = input.dict(by_alias=True)
    df = pd.DataFrame([data])
    prediction = model.predict(df)
    return {"prediction": prediction.tolist()}
