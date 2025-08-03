#copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Airflow DAG for orchestrating a monthly data pipeline.
This DAG performs the following steps:
1. Downloads required data for machine learning.
2. Cleans up the downloaded data.
3. Prepares the cleaned data for model training (e.g., hot encoding).
Tasks:
- download_data: Downloads raw data using a Python script.
- clean_up_data: Cleans and preprocesses the downloaded data.
- model_ready_model: Prepares the cleaned data for model consumption.
Configuration:
- Loads pipeline configuration using `ConfigLoader`.
- Uses custom utility functions for running scripts and logging.
Schedule:
- Runs monthly, starting from January 1, 2025.
- Retries once on failure.
- Does not perform catchup runs.
Tags:
- data_pipeline
- download_data
- clean_data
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
    'retries': 1,
}

epoch = int(time.time())


with DAG(
    'data_pipeline_dag',
    default_args=default_args,
    schedule_interval='@monthly',
    catchup=False,
    description='Downloads required data for ML learning',
    tags=['data_pipeline', 'download_data', 'clean_data']
) as dag:

    def download_data():
        # Download data logic here
        logger.info("Starting data download...")
        run_python_script(f"{scripts_path}download_data.py")

    def clean_up_data():
        # Clean up data logic here
        logger.info("Cleaning up data...")
        run_python_script(f"{scripts_path}cleanup_data.py")

    def model_ready_data():
        # Prepare data for model training
        logger.info("Preparing data for model training...")
        run_python_script(f"{scripts_path}hot_encode_data.py")          

    t_download_data = PythonOperator(
        task_id='download_data',
        python_callable=download_data
    )

    t_clean_up_data = PythonOperator(
        task_id='clean_up_data',
        python_callable=clean_up_data
    )

    t_model_ready_model = PythonOperator(
        task_id='model_ready_model',
        python_callable=model_ready_data
    )

    # Set task dependencies
    t_download_data >> t_clean_up_data >> t_model_ready_model

    