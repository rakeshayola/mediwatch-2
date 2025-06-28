# Mediwatch

## Business Problem

Patient readmission remains a key challenge in healthcare, leading to:

- Financial strain on healthcare systems  
- Potential gaps in post-discharge care  
- Patient dissatisfaction and poor outcomes  

Reducing readmission is essential for:

- Enhancing care quality  
- Ensuring smooth transition from hospital to home  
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
- Continuous updates in response to changing patient care dynamics  
- Secure, reliable, and ethical use of ML models in production  

---

## ML Lifecycle Evaluation

This project evaluates your understanding of the **entire ML lifecycle**, including:

- Data ingestion and preparation  
- Model training and evaluation  
- Deployment and monitoring  
- Application of MLOps best practices  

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

---

### Null Columns (NA%)

- `max_glu_serum`: 94.7%  
- `A1Cresult`: 83.3%  

---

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
| Other            | Multiple ranges     | ~12%   | -     | Skin, mental, infectious, blood, pregnancy, etc. |

---

## Project Overview

This repository implements a complete **MLOps workflow** for predicting hospital readmission risk in diabetic patients.

### Key Features

- Focus on **HbA1c testing**, **medication changes**, and **readmission rates**  
- Structured dataset (~100k records × 50 features)  
- Includes extensive **EDA and preprocessing**  

---

## Data Pipelines (Airflow DAGs)

1. **Data Pipeline**  
   - Downloads, cleans, and processes the dataset  

2. **Model Evaluation Pipeline**  
   - Trains models (Random Forest, XGBoost)  
   - Logs experiments to MLflow  

3. **Model Deployment Pipeline**  
   - Registers best model in MLflow  
   - Pushes model to production  

Utilities in `airflow_dags/common` handle config loading and logging.

---

## Model Training & Evaluation

Scripts under `airflow_dags/scripts`:

- `evaluate_model.py`  
  - Trains models  
  - Logs metrics (e.g., ROC AUC) using MLflow  
- `deploy_model.py`  
  - Fetches best model from MLflow  
  - Registers as `BestClassifier`  

---

## API & User Interface

- **FastAPI** backend for serving predictions  
- Loads model by name and version from MLflow  
- Outputs: `<30`, `>30`, or `No` readmission  

- **Streamlit UI**  
  - Collects user input  
  - Displays predictions  
  - Runs drift detection via **Evidently**

---

## Deployment Infrastructure

- **Kubernetes Helm charts** for:
  - Airflow
  - MLflow
  - Jenkins
  - Streamlit  

- `bootstrap.sh` provisions:
  - Local Minikube cluster  
  - Docker, Helm, kubectl  
  - Ingress rules and component setup  

---

## License

This repository is released under the **MIT License**.  
You are free to use, modify, and distribute the code with appropriate attribution.

---
