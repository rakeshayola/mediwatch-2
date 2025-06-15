FROM python:3.12-slim

WORKDIR /app
COPY api/app.py .

RUN pip install mlflow fastapi uvicorn pandas scikit-learn xgboost

# Install the package as airflow user (editable, no build isolation)
COPY airflow_dags/common /opt/common/
COPY airflow_dags/setup /opt/setup/
RUN pip install /opt/setup

EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
