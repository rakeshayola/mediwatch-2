from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import mlflow

# Function to log a simple MLflow run
def mlflow_test_run():
    mlflow.set_tracking_uri("http://mlflow.mlflow.svc.cluster.local")  # Update this if needed
    mlflow.set_experiment("Airflow_MLflow_Test")

    with mlflow.start_run(run_name="test_run_from_airflow"):
        mlflow.log_param("param1", 42)
        mlflow.log_metric("accuracy", 0.91)
        mlflow.set_tag("stage", "testing")
        print("MLflow test run completed.")

# Define the DAG
with DAG(
    dag_id='mlflow_test_dag',
    start_date=datetime(2023, 1, 1),
    schedule_interval=None,  # Run manually
    catchup=False,
    tags=["mlflow", "test"],
) as dag:

    run_mlflow = PythonOperator(
        task_id="mlflow_test_task",
        python_callable=mlflow_test_run
    )

    run_mlflow
