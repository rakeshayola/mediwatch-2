#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
FROM python:3.12-slim

# Create folder with full permissions
RUN mkdir -p /mlartifacts && chmod -R 777 /mlartifacts

WORKDIR /app
COPY api/app.py .

RUN pip install mlflow fastapi uvicorn pandas scikit-learn xgboost

# Install the package as airflow user (editable, no build isolation)
COPY airflow_dags/common /opt/common/
COPY airflow_dags/setup /opt/setup/
COPY airflow_dags/config /opt/airflow/dags/config/
RUN pip install /opt/setup

EXPOSE 5000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]

