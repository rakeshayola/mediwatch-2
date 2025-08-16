# Mediwatch
Mediwatch is an MLOps-driven pipeline for patient readmission prediction, integrating **Apache Airflow**, **MLflow**, **FastAPI**, **Evidently AI**, **Kubernetes**, and **Jenkins** for automated orchestration, model lifecycle management, and deployment.



## Table of Contents

- [Business Problem](#business-problem)
- [Technical Problem](#technical-problem)
- [Objective](#objective)
- [ML Lifecycle Evaluation](#ml-lifecycle-evaluation)
- [Dataset Summary](#dataset-summary)
  - [Selected Fields](#selected-fields)
  - [Null Columns](#null-columns)
  - [Columns Considered for EDA](#columns-considered-for-eda)
- [Diagnosis Group Mapping](#diagnosis-group-mapping)
- [Project Overview](#project-overview)
  - [System Architecture](#system-architecture)
  - [Features](#features)
  - [Prerequisites](#prerequisites)
  - [Setup Instructions](#setup-instructions)
- [Developer Guide](#developer-guide)
- [Data Pipelines (Airflow DAGs)](#data-pipelines-airflow-dags)
- [Model Training & Evaluation](#model-training--evaluation)
- [API & User Interface](#api--user-interface)
- [Deployment Infrastructure](#deployment-infrastructure)
- [Model Prediction API – Endpoint Documentation](#model-prediction-api--endpoint-documentation)
  - [Overview](#overview)
  - [Endpoints & HTTP Methods](#endpoints--http-methods)
  - [HTTP Method Summary Table](#http-method-summary-table)
- [License](#license)

---

## Business Problem

Patient readmission remains a key challenge in healthcare, leading to:

- Financial strain on healthcare systems
- Potential gaps in post-discharge care
- Patient dissatisfaction and poor outcomes

Reducing readmission is essential for:

- Enhancing care quality
- Ensuring smooth transitions from hospital to home
- Promoting patient recovery and well-being

---

## Technical Problem

**MediWatch** aims to design a **predictive model** to assess and anticipate the likelihood of patient readmission using:

- Medical history
- Demographic data
- Treatment protocols
- Post-discharge follow-ups

The system identifies high-risk patients for personalized intervention.

---

## Objective

Integrating **MLOps** into the ML pipeline enables:

- Smooth deployment of predictive models into healthcare systems
- Model monitoring and version control
- Continuous updates to match evolving patient care dynamics
- Secure, reliable, and ethical ML model usage in production

---

## ML Lifecycle Evaluation

This project evaluates your understanding of the **complete ML lifecycle**, including:

- Data ingestion and preparation
- Model training and evaluation
- Deployment and monitoring
- Applying MLOps best practices

---

## Dataset Summary

- **Shape**: 101,766 rows × 50 columns

### Selected Fields

- `encounter_id`, `patient_nbr`: Identifiers
- `race`, `gender`, `age`: Demographics
- `time_in_hospital`: Length of stay
- `number_outpatient`, `number_emergency`, `number_inpatient`: Visit history
- `change`, `diabetesMed`, `readmitted`: Treatment and outcomes
- `diag_1`, `diag_2`, `diag_3`: Diagnoses
- `A1Cresult`: HbA1c measurement


### Columns Considered for EDA

- `encounter_id`, `patient_nbr`, `race`, `gender`, `age`
- `time_in_hospital`, `number_outpatient`, `number_emergency`, `number_inpatient`
- `change`, `diabetesMed`, `readmitted`, `diag_1`, `diag_2`, `diag_3`

---

## Diagnosis Group Mapping

| Group            | ICD Ranges         | Count  | %     | Description                                      |
|------------------|--------------------|--------|-------|--------------------------------------------------|
| Circulatory      | 390–459, 785       | 21,411 | 30.6% | Circulatory system diseases                      |
| Respiratory      | 460–519, 786       | 9,490  | 13.6% | Respiratory system diseases                      |
| Digestive        | 520–579, 787       | 6,485  | 9.3%  | Digestive system diseases                        |
| Diabetes         | 250.xx             | 5,747  | 8.2%  | Diabetes mellitus                                |
| Injury           | 800–999            | 4,697  | 6.7%  | Injury and poisoning                             |
| Musculoskeletal  | 710–739            | 4,076  | 5.8%  | Musculoskeletal diseases                         |
| Genitourinary    | 580–629, 788       | 3,435  | 4.9%  | Genitourinary diseases                           |
| Neoplasms        | 140–239            | 2,536  | 3.6%  | Neoplasms and cancers                            |
| Other            | Multiple ranges    | ~12%   | -     | Skin, mental, infectious, blood, pregnancy, etc.|


## Project Overview

This repository implements a complete **MLOps workflow** for predicting hospital readmission risk in diabetic patients.

---

### System Architecture

![Mediwatch Architecture](docs/images/mediwatch_architecture.png)

---

### Features

- **Data Pipeline**  
  - Automated data download & cleanup via Airflow  
  - Drift detection with Evidently AI  

- **Model Pipeline**  
  - Model training & evaluation with MLflow tracking  
  - Best model registration & deployment  
  - Continuous monitoring for drift  

- **Deployment**  
  - REST API with FastAPI for model serving  
  - CI/CD with Jenkins & Kubernetes  
  - Integration with Streamlit UI  

---

### Prerequisites

- Python 3.9+
- Docker
- Kubernetes (MicroK8s or Minikube)
- Helm
- MLflow
- Airflow
- Jenkins

---

### Setup Instructions

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/mediwatch.git
   cd mediwatch

2. **Bootstrap & Installation**
    The installer script **`bootstrap_mk8s.sh`** sets up everything end-to-end.
    ```bash
    ./bootstrap_mk8s.sh install

2. **Jenkins**
   Install jenkins configuration to build the backend and UI      

    ``` bash
    make jenkins-restore  

 Login in to Jenkins and run the build jobs to install UI and backend api.

  ***user: admin***  
  ***password: ADmin$123***

 ![Jenkins pipeline](docs/images/jenkins.png)

3. **Application Access**
Login in to UI to get pridiction for patent data.

**URL for UI**: http://mediwatchui.local

![Mediwatch Pipeline Demo](docs/images/ui.gif)
---

## Documentation

For comprehensive documentation and navigation help, see the [Documentation Index](docs/DOCUMENTATION_INDEX.md).

**Quick Links:**
- **[User Guide](docs/USER_GUIDE.md)** - Complete technical guide
- **[API Documentation](api/README.md)** - FastAPI service details
- **[Pipeline Documentation](airflow_dags/README.md)** - Airflow DAGs and scripts
- **[UI Documentation](ui/README.md)** - Streamlit interface guide
- **[Infrastructure Guide](config/README.md)** - Kubernetes and deployment
- **[Contributing Guide](CONTRIBUTING.md)** - Development workflow


## Developer Guide
Technical guide to project [Developer Guide](docs/USER_GUIDE.md)   


## Data Pipelines (Airflow DAGs)

1. **Data Pipeline**: Downloads, cleans, and processes the dataset.
2. **Model Evaluation Pipeline**: Trains models (Random Forest, XGBoost) and logs experiments to MLflow.
3. **Model Deployment Pipeline**: Registers and pushes the best model to production via MLflow.
4. **Utilities in `airflow_dags/common`** handle configuration loading and logging.

![Airflow](docs/images/airflow.png)
---

## Model Training & Evaluation

Scripts in `airflow_dags/scripts`:

- `evaluate_model.py`: Trains models and logs metrics (e.g., ROC AUC) using MLflow.
- `deploy_model.py`: Fetches the best model from MLflow and registers it as `BestClassifier`.
![Train](docs/images/mlflow-1.png)
![Evaluvate](docs/images/mlflow-2.png)

---

## API & User Interface

- **FastAPI** backend for prediction serving:
  - Loads models by name/version from MLflow.
  - Returns predictions (`<30`, `>30`, `No` readmission).

![API](docs/images/fastapi.png)

- **Streamlit UI**:
  - Collects user inputs.
  - Displays prediction outcomes.
  - Performs drift detection using **Evidently**.

  **URL for UI**: http://mediwatchui.local

![Mediwatch Pipeline Demo](docs/images/ui.gif)

- Collects patient details (hospital stay, visits, diagnosis, race, gender, age, medication status).​
- Sends input data to a prediction API and displays the predicted class, summary, and confidence.​
- Allows saving input data and prediction to the server for future model training.
- Compares the latest patient input with historical data using Evidently's DataDriftPreset.​
- Displays a sortable drift table and a color-coded bar chart of feature drift scores.​
- Provides an option to download the drift report as CSV.


---

## Deployment Infrastructure

- **Kubernetes Helm charts** for:
  - Airflow
  - MLflow
  - Jenkins
  - Streamlit


# Model Prediction API – Endpoint Documentation

## Overview
This API serves a machine learning model stored in the **MLflow Model Registry** using **FastAPI**.  
It supports:
- Making predictions
- Switching model versions
- Listing available versions
- Managing and retrieving historical input data
- Checking API health and configuration

---

## Endpoints & HTTP Methods

### 1. `GET /` – Root
**Purpose:**  
Returns a welcome message and a hint to use `/predict`.

**Example Response:**
```json
{
  "message": "Welcome to the model prediction API. Use /predict to make predictions."
}
```

---

### 2. `GET /health` – Health Check
**Purpose:**  
Checks if the API is running and the model is loaded.

**Example Response:**
```json
{
  "status": "ok",
  "model_loaded": true
}
```

---

### 3. `GET /config` – Get Configuration
**Purpose:**  
Returns the loaded configuration parameters for the API.

---

### 4. `GET /model_info` – Model Metadata
**Purpose:**  
Returns the current model’s name, version, and load status.

**Example Response:**
```json
{
  "model_name": "patient_readmission_model",
  "model_version": "1",
  "model_loaded": true
}
```

---

### 5. `GET /model_versions` – List Available Versions
**Purpose:**  
Retrieves all available model versions from the MLflow Model Registry.

**Example Response:**
```json
{
  "model_name": "patient_readmission_model",
  "available_versions": ["1", "2", "3"]
}
```

---

### 6. `POST /set_model_version` – Switch Model Version
**Purpose:**  
Loads and activates a different model version without restarting the API.

**Query Parameter:**
- `version` (string, required) – Model version to load.

**Example Request:**
```
POST /set_model_version?version=2
```

**Example Response:**
```json
{
  "status": "success",
  "active_version": "2"
}
```

---

### 7. `POST /predict` – Make Prediction
**Purpose:**  
Accepts patient data and returns a prediction along with a human-readable summary.

**Request Body (JSON Example):**
```json
{
  "time_in_hospital": 5,
  "number_outpatient": 2,
  "number_emergency": 0,
  "number_inpatient": 1,
  "race_AfricanAmerican": false,
  "race_Asian": false,
  "race_Caucasian": true,
  "race_Hispanic": false,
  "race_Other": false,
  "gender_Female": true,
  "gender_Male": false,
  "age_50_60": true,
  "age_60_70": false,
  "change_Ch": true,
  "change_No": false,
  "diabetesMed_No": true,
  "diabetesMed_Yes": false,
  "diag_circulatory": 1.0,
  "diag_respiratory": 0.0,
  "diag_digestive": 0.0,
  "diag_diabetes": 0.0,
  "diag_injury": 0.0,
  "diag_musculoskeletal": 0.0,
  "diag_genitourinary": 0.0,
  "diag_neoplasms": 0.0,
  "diag_other": 0.0
}
```

**Example Response:**
```json
{
  "prediction": [0.0],
  "summary": ["No readmission"]
}
```

---

### 8. `POST /save_form` – Save Raw Form Data
**Purpose:**  
Stores raw user-provided form data into the historical CSV file.

**Request Body:**  
Any JSON object containing user input data.

**Example Response:**
```json
{
  "status": "success",
  "message": "Data saved successfully"
}
```

---

### 9. `GET /historic_data` – Retrieve Historical Records
**Purpose:**  
Returns saved user input history.

**Query Parameter (optional):**
- `n` (integer) – Number of most recent records to return.

**Example Request:**
```
GET /historic_data?n=10
```

**Example Response:**
```json
{
  "status": "success",
  "total_records": 100,
  "returned_records": 10,
  "data": [...]
}
```

---

### 10. `DELETE /clear_history` – Delete Historical Records
**Purpose:**  
Deletes stored history.

**Query Parameter (optional):**
- `n` (integer) – Number of most recent records to delete. If omitted, deletes all.

**Example Request:**
```
DELETE /clear_history?n=5
```

**Example Response:**
```json
{
  "status": "success",
  "message": "Last 5 records cleared."
}
```

---

## HTTP Method Summary Table

| Method  | Endpoint            | Purpose                                      |
|---------|---------------------|----------------------------------------------|
| `GET`   | `/`                 | Welcome message                              |
| `GET`   | `/health`           | Check API & model health                     |
| `GET`   | `/config`           | Get current configuration                    |
| `GET`   | `/model_info`       | Get current model metadata                   |
| `GET`   | `/model_versions`   | List available model versions                |
| `POST`  | `/set_model_version`| Switch to a different model version          |
| `POST`  | `/predict`          | Make a prediction with the active model      |
| `POST`  | `/save_form`        | Save raw form data to historical storage     |
| `GET`   | `/historic_data`    | Retrieve saved historical data               |
| `DELETE`| `/clear_history`    | Delete all or recent historical records      |


---
**Author:** Rakesh Ayolasomyajul  
**© 2025 Rakesh Ayolasomyajul. All rights reserved.**
