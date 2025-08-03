#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
This script performs data ingestion, diagnosis code mapping, categorical encoding, and data cleaning for medical records.
Main Steps:
1. Loads configuration and reads cleaned data from CSV.
2. Maps primary diagnosis codes ('diag_1', 'diag_2', 'diag_3') to diagnosis groups using ICD-9 code ranges.
3. Encodes diagnosis group proportions per row as normalized counts.
4. Applies one-hot encoding to categorical columns: 'race', 'gender', 'age', 'change', 'diabetesMed'.
5. Maps 'readmitted' values to numerical admission status.
6. Drops unnecessary columns for model evaluation.
7. Saves the final cleaned dataset to CSV and removes intermediate files.
Dependencies:
- pandas
- numpy
- category_encoders
- logging
- common.utils (for logger)
- common.config_loader (for configuration)
Configuration:
- Expects configuration object with 'data_path', 'clean_data_file', and 'final_data_file'.
Output:
- Final cleaned CSV file ready for modeling.
"""


import os
import gdown
import zipfile
import pandas as pd
from pathlib import Path
import logging
import sys
from common.utils import init_logger
import numpy as np
import pandas as pd
from enum import Enum
import category_encoders as ce
from common.config_loader import ConfigLoader

logger = init_logger(__name__)

logger.info("Starting data ingestion script...")

# Your ingestion logic here

loader = ConfigLoader()
config = loader.get()
data_path = config.data_path
data_file = config.clean_data_file

# read the data
logger.info(f"Reading data from {data_path}{data_file}")
mw_data_required = pd.read_csv(data_path+data_file)

# --------------------------
# Define diagnosis groups
# --------------------------
class DiagnosisGroup(Enum):
    CIRCULATORY = 'diag_circulatory'
    RESPIRATORY = 'diag_respiratory'
    DIGESTIVE = 'diag_digestive'
    DIABETES = 'diag_diabetes'
    INJURY = 'diag_injury'
    MUSCULOSKELETAL = 'diag_musculoskeletal'
    GENITOURINARY = 'diag_genitourinary'
    NEOPLASMS = 'diag_neoplasms'
    OTHER = 'diag_other'


diagnosis_groups = [group.value for group in DiagnosisGroup]

# --------------------------
# Mapping function for diagnosis codes
# --------------------------
def map_primary_diagnosis(code):
    try:
        code = str(code)
        if code.startswith('250'):
          return DiagnosisGroup.DIABETES.value
        code = int(float(code))
        if (390 <= code <= 459) or code == 785:
            return DiagnosisGroup.CIRCULATORY.value
        elif (460 <= code <= 519) or code == 786:
            return DiagnosisGroup.RESPIRATORY.value
        elif (520 <= code <= 579) or code == 787:
            return DiagnosisGroup.DIGESTIVE.value
        elif (800 <= code <= 999):
            return DiagnosisGroup.INJURY.value
        elif (710 <= code <= 739):
            return DiagnosisGroup.MUSCULOSKELETAL.value
        elif (580 <= code <= 629) or code == 788:
            return DiagnosisGroup.GENITOURINARY.value
        elif (140 <= code <= 239):
            return DiagnosisGroup.NEOPLASMS.value
        else:
            return DiagnosisGroup.OTHER.value
    except:
        return DiagnosisGroup.OTHER.value

# --------------------------
# Normalize counts per row
# --------------------------
def encode_diagnosis_proportions(row):
    # Map each diagnosis field
    groups = [
        map_primary_diagnosis(row.get('diag_1')),
        map_primary_diagnosis(row.get('diag_2')),
        map_primary_diagnosis(row.get('diag_3')),
    ]
    # Count each group and normalize over 3
    return pd.Series({group: groups.count(group) / 3.0 for group in diagnosis_groups})

# Ensure mw_data_required is your DataFrame with 'diag_1', 'diag_2', 'diag_3'
diagnosis_props_df = mw_data_required.apply(encode_diagnosis_proportions, axis=1)

# Merge the new columns into original dataframe
mw_data_required = pd.concat([mw_data_required, diagnosis_props_df], axis=1)


# Your categorical columns
categorical_cols = ['race', 'gender', 'age', 'change', 'diabetesMed']
# Apply one-hot encoding using pandas
mw_data_required = pd.get_dummies(mw_data_required, columns=categorical_cols, drop_first=False)

# Map
# Assuming:
# - '<30' means returing
#-  '>30' means frequent
# - 'No' means not readmitted or new patient
mw_data_required['admited_value'] = mw_data_required['readmitted'].map(
    {'<30': 1, '>30': 2, 'NO': 0, 'No': 0,}
)

# data prep for mode evaluation
drop_columns = ['diag_1', 'diag_2', 'diag_3','A1Cresult','race_?','gender_Unknown/Invalid','readmitted']

clean_data= mw_data_required.drop(columns=drop_columns)
clean_data.head()

logger.info(clean_data.info())
logger.info(clean_data.head())

# Save the cleaned data
output_file = os.path.join(data_path, config.final_data_file)
clean_data.to_csv(output_file, index=False)
logger.info(f"Final data saved to {output_file}")

#clean intermediate files
c_file = os.path.join(data_path, config.clean_data_file)
if os.path.exists(c_file):
    os.remove(c_file)
    logger.info(f"Removed intermediate file: {c_file}")      
    