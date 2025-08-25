# Mediwatch Airflow DAGs

## Overview

This directory contains Apache Airflow DAGs (Directed Acyclic Graphs) for orchestrating the end-to-end MLOps pipeline for patient readmission prediction. The pipeline includes data ingestion, preprocessing, model training, evaluation, and deployment phases.

## Architecture

```
airflow_dags/
├── common/              # Shared utilities
│   ├── __init__.py     # Package initialization
│   ├── config_loader.py # Configuration management
│   └── utils.py        # Logging and utility functions
├── config/             # Configuration files
│   └── config.prd.yaml # Production configuration
├── scripts/            # Pipeline scripts
│   ├── download_data.py    # Data download script
│   ├── cleanup_data.py     # Data cleaning script
│   ├── hot_encode_data.py  # Feature encoding script
│   ├── evaluate_model.py   # Model training & evaluation
│   └── deploy_model.py     # Model deployment script
├── setup/              # Package setup
│   └── setup.py       # Setup script for common package
├── data_pipeline.py        # Data processing DAG
├── model_deploy_pipeline.py # Model deployment DAG
└── model_evaluvate_pipeline.py # Model evaluation DAG
```

## DAGs

### 1. Data Pipeline (`data_pipeline_dag`)
**Schedule**: Monthly (`@monthly`)  
**Purpose**: Download, clean, and prepare data for model training

**Tasks**:
- `download_data`: Downloads raw diabetes dataset
- `clean_up_data`: Cleans and preprocesses the data
- `model_ready_model`: Performs feature encoding and final preparation

**Flow**: `download_data → clean_up_data → model_ready_model`

### 2. Model Evaluation Pipeline (`model_evaluate_pipeline_dag`)
**Schedule**: Daily (`@daily`)  
**Purpose**: Train and evaluate machine learning models

**Tasks**:
- `model_ready_model`: Executes model training and evaluation script

**Features**:
- Trains multiple models (Random Forest, XGBoost)
- Logs experiments to MLflow with metrics and artifacts
- Tracks ROC AUC performance for model comparison

### 3. Model Deployment Pipeline (`model_deploy_pipeline_dag`)
**Schedule**: Weekly (`@weekly`)  
**Purpose**: Deploy the best performing model to production

**Tasks**:
- `deploy_model`: Selects best model by ROC AUC and registers it in MLflow Registry

## Scripts

### Data Processing Scripts

#### `download_data.py`
- Downloads diabetes dataset from external source
- Extracts and validates data files
- Handles data ingestion pipeline

#### `cleanup_data.py`
- Performs data cleaning and validation
- Selects relevant columns for modeling
- Logs data quality metrics and statistics

#### `hot_encode_data.py`
- Maps diagnosis codes to medical categories
- Applies one-hot encoding to categorical variables
- Creates final feature set for model training

### Model Scripts

#### `evaluate_model.py`
- Trains multiple ML models with hyperparameter tuning
- Evaluates models using ROC AUC metrics
- Logs experiments, artifacts, and model signatures to MLflow
- Handles multi-class classification scenarios

#### `deploy_model.py`
- Queries MLflow for best performing model
- Loads model artifacts and saves locally
- Registers best model in MLflow Model Registry as "BestClassifier"

## Configuration

### Configuration Management
The pipeline uses a centralized configuration system:

```yaml
# config.prd.yaml
data_path: "/opt/airflow/dags/data/"
scripts_path: "/opt/airflow/dags/scripts/"
notebook_path: "/opt/airflow/dags/notebooks/"
output_path: "/opt/airflow/dags/output/"
data_file: "diabetic_data.csv"
clean_data_file: "diabetic_data_c.csv"
final_data_file: "diabetic_data_f.csv"
model_file: "diabetic_model.pkl"
model_name: "BestClassifier"
user_input_file: "users_inputs.csv"
```

### Environment Variables
- `APP_ENV`: Environment selector (default: "prd")

## Common Utilities

### ConfigLoader (`common/config_loader.py`)
- Loads YAML configuration based on environment
- Provides centralized configuration management
- Supports configuration overrides

### Utils (`common/utils.py`)
- `init_logger()`: Initializes logging with YAML configuration
- `run_python_script()`: Executes scripts with logging
- `parse_args()`: Command-line argument parsing
- `get_valid_mlflow_urls()`: MLflow connectivity validation

## Dependencies

- Apache Airflow
- MLflow
- Pandas
- Scikit-learn
- XGBoost
- Category Encoders
- PyYAML
- Requests

## Usage

### Running DAGs
1. Enable DAGs in Airflow UI at `http://airflow.local/`
2. Trigger manually or let them run on schedule
3. Monitor execution in Graph view

### Running Scripts Individually
```bash
# Inside Airflow container
python /opt/airflow/dags/scripts/download_data.py
python /opt/airflow/dags/scripts/cleanup_data.py
python /opt/airflow/dags/scripts/hot_encode_data.py
python /opt/airflow/dags/scripts/evaluate_model.py
python /opt/airflow/dags/scripts/deploy_model.py
```

### Debugging
- Check Airflow logs for task execution details
- Use `--debug` flag with scripts for verbose logging
- Monitor MLflow UI for experiment tracking

## Data Flow

1. **Raw Data** → Downloaded from external source
2. **Cleaned Data** → Preprocessed and validated
3. **Feature Data** → Encoded and ready for ML
4. **Trained Models** → Logged in MLflow with metrics
5. **Best Model** → Registered in MLflow Registry
6. **Production Model** → Served via API

## Model Lifecycle

1. **Training**: Multiple models trained with hyperparameter tuning
2. **Evaluation**: Performance measured using ROC AUC
3. **Selection**: Best model chosen based on metrics
4. **Registration**: Winner registered as "BestClassifier"
5. **Deployment**: API loads model from registry

## Monitoring

- Airflow UI provides task execution monitoring
- MLflow UI shows experiment tracking and model performance
- Custom logging provides detailed execution traces

## Author

Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.