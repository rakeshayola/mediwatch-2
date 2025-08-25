#copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
This Airflow DAG defines an end-to-end machine learning pipeline for model evaluation and deployment.
It loads configuration settings, initializes logging, and executes a Python script to evaluate the model.
The DAG is scheduled to run daily and is tagged for model pipeline, evaluation, and deployment tasks.
Tasks:
    - model_evaluvate: Runs the model evaluation script using a PythonOperator.
Configuration:
    - Loads script paths and other settings from a configuration loader.
Logging:
    - Initializes a logger for tracking pipeline execution.
DAG Arguments:
    - start_date: The date when the DAG starts running.
    - retries: Number of retries for failed tasks (set to 0).
    - schedule_interval: Runs daily.
    - catchup: Disabled to avoid backfilling.
Note:
    - The DAG uses a descriptive name and tags for easy identification.
    - The model evaluation logic is encapsulated in the `model_evaluvate` function.
"""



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
    'retries': 0,
}

epoch = int(time.time())


with DAG(
    # Use a more descriptive name for the DAG
    dag_id='model_evaluate_pipeline_dag',
    description='End-to-end ML pipeline with notebook integration',
    tags=['model_pipeline', 'evaluate_model', 'deploy_model'],
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
) as dag:

    def model_evaluvate():
        # Deploy model logic here
        run_python_script(f"{scripts_path}evaluate_model.py")          

    t_model_eval = PythonOperator(
        task_id='model_ready_model',
        python_callable=model_evaluvate
    )

    # Set task dependencies
    t_model_eval

    