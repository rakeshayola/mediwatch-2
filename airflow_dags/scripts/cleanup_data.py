# download the dataset
import os
import gdown
import zipfile
import pandas as pd
from pathlib import Path
import logging
import sys
from common.utils import init_logger
from common.config_loader import ConfigLoader

logger = init_logger(__name__)

logger.info("Starting data ingestion script...")

# Your ingestion logic here
loader = ConfigLoader()
config = loader.get()
data_path = config.data_path
data_file = config.data_file

# read the data
logger.info(f"Reading data from {data_path}{data_file}")
mw_data = pd.read_csv(data_path+data_file)

# Data information.
logger.info(mw_data.head(4))
logger.info('------------ Shape ---------------------')
logger.info("Shape : ",mw_data.shape)
logger.info(mw_data.value_counts('readmitted'))
logger.info('------------ Info ---------------------')
logger.info(mw_data.info())
logger.info('------------ Nulls ---------------------')
logger.info(mw_data.isnull().sum())
logger.info('------------ Na ---------------------')
logger.info(mw_data.isna().sum())
logger.info('------------ Details ---------------------')
logger.info(mw_data.describe())

# drop columns that are not significant for model fit.
required_columns = [
    'race', 'gender', 'age', 'time_in_hospital', 'number_outpatient',
    'number_emergency', 'number_inpatient', 'diag_1', 'diag_2', 'diag_3',
     'A1Cresult', 'change', 'diabetesMed', 'readmitted'
]

mw_data_required = mw_data[required_columns]
logger.info(mw_data_required.shape)
for col in mw_data_required.columns:
    logger.info(f"\n=== {col} ===")
    if col not in ['diag_1', 'diag_2', 'diag_3']:
      logger.info(f"Unique Count: {mw_data_required[col].nunique()}")
      logger.info(f"Unique Values: {mw_data_required[col].unique()}")

# Save the cleaned data
output_file = os.path.join(data_path, config.clean_data_file)
mw_data_required.to_csv(output_file, index=False)
logger.info(f"Cleaned data saved to {output_file}")
