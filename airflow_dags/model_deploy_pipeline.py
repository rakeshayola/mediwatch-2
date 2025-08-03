#copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Airflow DAG for deploying a machine learning model to production.
This pipeline uses a PythonOperator to execute the deployment script specified in the configuration.
Configuration is loaded from a custom ConfigLoader, and logging is initialized for monitoring.
The DAG is scheduled to run weekly and is tagged for identification.
Tasks:
    - deploy_model: Runs the deployment script to move the ready model to production.
Modules:
    - airflow: For DAG and operator management.
    - common.utils: Utility functions for running scripts and initializing logger.
    - common.config_loader: Loads configuration settings.
Attributes:
    - logger: Logger instance for this module.
    - config: Loaded configuration object.
    - scripts_path: Path to the scripts directory from configuration.
    - default_args: Default arguments for the DAG.
    - epoch: Current epoch time for unique identification.
DAG Arguments:
    - start_date: The date when the DAG starts running.
    - retries: Number of retries for failed tasks.
    - schedule_interval: Frequency of DAG execution (weekly).
    - catchup: Whether to perform backfill for missed intervals.
    - description: Brief description of the DAG.
    - tags: List of tags for categorization.
Usage:
    - Ensure configuration and deployment script are correctly set up.
    - Trigger the DAG manually or let it run on schedule.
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

    