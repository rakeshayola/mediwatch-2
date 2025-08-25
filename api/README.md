# Mediwatch REST API

## Overview

The Mediwatch REST API is a FastAPI-based service that serves machine learning models for patient readmission prediction. It integrates with MLflow Model Registry to load and manage different model versions dynamically.

## Features

- **Model Serving**: Serves ML models from MLflow Model Registry
- **Version Management**: Switch between different model versions at runtime
- **Prediction Endpoints**: Make predictions on patient data
- **Historical Data**: Save and retrieve user input data
- **Health Monitoring**: API health checks and configuration endpoints

## Architecture

The API consists of:
- **FastAPI Application** (`app.py`): Main application with prediction endpoints
- **Configuration** (`config/`): Helm charts and deployment configurations
- **Model Management**: Dynamic model loading from MLflow Registry

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| GET | `/config` | Get API configuration |
| GET | `/model_info` | Current model metadata |
| GET | `/model_versions` | List available model versions |
| POST | `/set_model_version` | Switch model version |
| POST | `/predict` | Make predictions |
| POST | `/save_form` | Save user input data |
| GET | `/historic_data` | Retrieve historical data |
| DELETE | `/clear_history` | Clear historical records |

## Environment Variables

- `MODEL_NAME`: Name of the model in MLflow Registry (default: "BestClassifier")
- `MODEL_VERSION`: Version of the model to load (e.g., "1")

## Configuration

The API uses the common configuration loader to access:
- Data paths
- File names
- MLflow tracking URIs

## Deployment

The API is deployed using Helm charts with Kubernetes:

```bash
helm upgrade --install mediwatchapi ./config \
  --set image.repository=registry.local:32000/mediwatch-rest-api \
  --set image.tag=latest \
  --set env.MODEL_NAME=BestClassifier \
  --set env.MODEL_VERSION=1
```

## Usage Example

```python
import requests

# Make a prediction
response = requests.post("http://mediwatchapi.local/predict", 
    json={
        "time_in_hospital": 5,
        "number_outpatient": 2,
        "race_Caucasian": True,
        "gender_Female": True,
        "age_50_60": True,
        "diag_circulatory": 1.0,
        # ... other features
    }
)
print(response.json())
```

## Model Input Schema

The API expects input data with the following features:
- Hospital stay metrics (time_in_hospital, number_outpatient, etc.)
- Demographics (race, gender, age groups)
- Medical indicators (change, diabetesMed)
- Diagnosis proportions (diag_circulatory, diag_respiratory, etc.)

See `InputData` class in `app.py` for the complete schema.

## Thread Safety

The API uses thread-safe model loading with locks to ensure safe model version switching during runtime.

## Error Handling

- Model loading failures are logged and return appropriate HTTP status codes
- Invalid input data returns validation errors
- MLflow connectivity issues are handled gracefully

## Dependencies

- FastAPI
- MLflow
- Pandas
- Pydantic
- Custom common utilities

## Author

Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.