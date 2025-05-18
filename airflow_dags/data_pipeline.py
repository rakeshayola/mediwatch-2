from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.providers.papermill.operators.papermill import PapermillOperator
from datetime import datetime
import os
import time

scripts_path = "python /opt/airflow/dags/scripts/"
notebook_path =  "/opt/airflow/dags/notebooks/"
output_path =  "/opt/airflow/dags/output/"

default_args = {
    'start_date': datetime(2025, 1, 1),
    'retries': 1,
}


epoch = int(time.time())


with DAG(
    'ml_pipeline_dag',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
    description='End-to-end ML pipeline with notebook integration',
) as dag:

    def ingest_data():
        # Ingest data logic here
        os.system(f"{scripts_path}ingest_data.py")

    def evaluate_model():
        os.system(f"{scripts_path}evaluate_model.py")

    def deploy_model():
        os.system(f"{scripts_path}deploy_model.py")

    ingest_task = PythonOperator(
        task_id='ingest_data',
        python_callable=ingest_data
    )

    train_task = PapermillOperator(
        task_id="train_model",
        input_nb=f"{notebook_path}data_load.ipynb",
        output_nb=f"{output_path}train_model_output-{epoch}.ipynb",
        parameters={
            "date": "{{ ds }}",
            "n_estimators": 150
        },
    )

    evaluate_task = PythonOperator(
        task_id='evaluate_model',
        python_callable=evaluate_model
    )

    deploy_task = PythonOperator(
        task_id='deploy_model',
        python_callable=deploy_model
    )

    # Set task dependencies
    ingest_task >> train_task >> evaluate_task >> deploy_task
