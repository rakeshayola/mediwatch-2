from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.providers.papermill.operators.papermill import PapermillOperator
from datetime import datetime
import os
import time
import logging
from common.utils import run_python_script, init_logger
from common.config_loader import ConfigLoader

logger = init_logger(__name__)

# Load configuration
loader = ConfigLoader()
config = loader.get()
scripts_path = config.scripts_path

default_args = {
    'start_date': datetime(2025, 1, 1),
    'retries': 1,
}

epoch = int(time.time())


with DAG(
    'model_deploy_pipeline_dag',
    default_args=default_args,
    schedule_interval='@weekly',
    # schedule_interval='@once',  # For testing purposes, you can set it to '@once'
    # schedule_interval=None,  # Uncomment this line if you want to run it manually
    catchup=False,
    description='Deploy the ready model to production',
    tags=['model_pipeline', 'deploy_mode']
) as dag:

    def deploy_mode():
        # Ingest data logic here
        run_python_script(f"{scripts_path}deploy_model.py")

    t_model_deploy = PythonOperator(
        task_id='deploy_model',
        python_callable=deploy_mode
    )

    # Set task dependencies
    t_model_deploy 

    