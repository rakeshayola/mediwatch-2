from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.providers.papermill.operators.papermill import PapermillOperator
from datetime import datetime
import os
import time
import logging

logger = logging.getLogger(__name__)
# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

scripts_path = "/opt/airflow/dags/scripts/"
notebook_path =  "/opt/airflow/dags/notebooks/"
output_path =  "/opt/airflow/dags/output/"

default_args = {
    'start_date': datetime(2025, 1, 1),
    'retries': 1,
}

epoch = int(time.time())

import subprocess

def run_script(script_name):
    logger.info(f"Running script: {script_name}")
    result = subprocess.run(
        ["python", f"{scripts_path}{script_name}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    if result.stdout:
        logger.info(result.stdout)
    
    if result.stderr:
        logger.error(result.stderr)
    
    if result.returncode != 0:
        raise Exception(f"{script_name} failed with return code {result.returncode}")


with DAG(
    'ml_pipeline_dag',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
    description='End-to-end ML pipeline with notebook integration',
) as dag:

    def ingest_data():
        # Ingest data logic here
        run_script("ingest_data.py")

    def evaluate_model():
        # Evaluate model logic here
        run_script("evaluate_model.py")

    def deploy_model():
        # Deploy model logic here
        run_script("deploy_model.py")          

    ingest_task = PythonOperator(
        task_id='ingest_data',
        python_callable=ingest_data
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
    ingest_task >> evaluate_task >> deploy_task
