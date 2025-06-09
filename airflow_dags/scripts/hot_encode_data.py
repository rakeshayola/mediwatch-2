# download the dataset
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

import numpy as np
import pandas as pd
from enum import Enum
import category_encoders as ce

class DiagnosisGroup(Enum):
    CIRCULATORY = 'circulatory'
    RESPIRATORY = 'respiratory'
    DIGESTIVE = 'digestive'
    DIABETES = 'diabetes'
    INJURY = 'injury'
    MUSCULOSKELETAL = 'musculoskeletal'
    GENITOURINARY = 'genitourinary'
    NEOPLASMS = 'neoplasms'
    OTHER = 'other'
    UNKNOWN = 'unkown'



# Define all known categories
diagnosis_groups = [group.value for group in DiagnosisGroup]
print(diagnosis_groups)


def safe_float(x):
    try:
        return float(x)
    except:
        return np.nan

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
        return DiagnosisGroup.UNKNOWN.value


# Function to combine diag_1, diag_2, diag_3 and encode as binary string


def encode_combined_binary(row):
    diagnoses = {
        map_primary_diagnosis(row['diag_1']),
        map_primary_diagnosis(row['diag_2']),
        map_primary_diagnosis(row['diag_3'])
    }
    binary = ''.join(['1' if group in diagnoses else '0' for group in diagnosis_groups])
    return pd.Series([binary, list(diagnoses)])

# Apply the combined encoder
mw_data_required[['diag_binary', 'diag_group']] = mw_data_required.apply(encode_combined_binary, axis=1)

# Also add the integer version
mw_data_required['diag_value'] = mw_data_required['diag_binary'].apply(lambda x: int(x, 2))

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
drop_columns = ['diag_1', 'diag_2', 'diag_3','A1Cresult','diag_binary','race_?','gender_Unknown/Invalid','readmitted']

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