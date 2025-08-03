#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Script for cleaning and preprocessing healthcare data for model training.

This script performs the following steps:
1. Initializes logging and configuration.
2. Loads raw data from a specified CSV file.
3. Logs basic information about the dataset, including shape, value counts, nulls, NaNs, and descriptive statistics.
4. Selects a subset of columns relevant for modeling.
5. Logs unique counts and values for selected columns (excluding diagnosis columns).
6. Saves the cleaned dataset to a specified output file.

Dependencies:
  - pandas
  - logging
  - os
  - common.utils (init_logger)
  - common.config_loader (ConfigLoader)

Configuration:
  - Expects configuration to provide data paths and filenames.

Output:
  - Cleaned CSV file containing only the required columns for model fitting.
"""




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
logger.info(mw_data.shape)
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
