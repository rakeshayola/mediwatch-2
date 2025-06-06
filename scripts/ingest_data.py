# Fetch data from S3, database, or API
import pandas as pd

import kagglehub

# Download latest version
path = kagglehub.dataset_download("brandao/diabetes")

print("Path to dataset files:", path)
