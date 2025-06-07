# download the dataset
import os
import gdown
import zipfile
import pandas as pd
from pathlib import Path
import logging
import sys

# Set up logging
# Enable stdout logging
logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

data_path = "/opt/airflow/dags/data/"
data_file = "diabetic_data.csv"

def import_data():
  zip_url = " https://www.kaggle.com/api/v1/datasets/download/brandao/diabetes"
  zip_file_path = os.path.join(data_path, "mw_dataset.zip")

  if not os.path.exists(zip_file_path):
    logger.info(f"Downloading dataset from {zip_url} to {zip_file_path}")
    gdown.download(zip_url, zip_file_path, quiet=False)

  with zipfile.ZipFile(zip_file_path ,"r") as zip_ref:
    zip_ref.extractall(data_path)

logger.info(f"data ingest script started...{data_path}")
import_data()

# read the data
logger.info(f"Reading data from {data_path}{data_file}")
mw_data = pd.read_csv(data_path+data_file)

logger.info(f"Data shape: {mw_data.shape}")
logger.info(f"Data columns: {mw_data.columns.tolist()}")


