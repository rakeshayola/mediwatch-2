# Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Utility functions for logging, script execution, argument parsing, and MLflow URL validation.
Functions:
    init_logger(name: str = __name__, level: str = "INFO"):
        Initializes and returns a logger with the specified name and logging level.
        Loads logging configuration from a YAML file if available, otherwise uses basic configuration.
    run_python_script(script_path):
        Executes a Python script at the given path using a subprocess.
        Logs the script's stdout and stderr output.
        Raises an exception if the script exits with a non-zero return code.
    parse_args():
        Parses command-line arguments for local run and debug mode.
        Initializes the logger based on the debug flag.
        Returns the parsed arguments.
    get_valid_mlflow_urls(timeout=5):
        Checks a list of MLflow URLs for reachability.
        Returns the first reachable URL.
        Raises a ValueError if none are reachable.
"""

import pandas as pd
import logging
import logging.config
import yaml
import os
import sys
import argparse


#initialize logger with YAML configuration if available
def init_logger(name: str = __name__, level: str = "INFO"):
    config_path = "/opt/airflow/dags/config/logging.yaml"

    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f.read())
            logging.config.dictConfig(config)
    else:
        logging.basicConfig(
            stream=sys.stdout,
            level=level,
            format="%(asctime)s - %(levelname)s - %(message)s"
        )
    return logging.getLogger(name)

# Run a Python script and log its output
def run_python_script(script_path):
    import subprocess

    logger = init_logger("runner")
    logger.info(f"Running script: {script_path}")

    result = subprocess.run(
        ["python", script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    if result.stdout:
        logger.info("Script STDOUT:\n%s", result.stdout)
    if result.stderr:
        logger.error("Script STDERR:\n%s", result.stderr)

    if result.returncode != 0:
        raise Exception(f"{script_path} failed with return code {result.returncode}")

# Parse command-line arguments for local run and debug mode
def parse_args():
    parser = argparse.ArgumentParser(description="Train models and evaluate them.")
    parser.add_argument("--localrun", action="store_true", help="Run in local mode (default is False)")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    if args.debug:
        init_logger(level=logging.DEBUG)
    else:
        init_logger(level=logging.INFO)
    return args

import requests

# Validate MLflow URLs and return the first reachable one
def get_valid_mlflow_urls(timeout=5):
    # Example usage
    urls_to_check = ["http://mlflow.mlflow.svc.cluster.local","http://mlflow.local",]
    
    for url in urls_to_check:
        try:
            response = requests.get(url, timeout=timeout)
            if response.status_code == 200:
                print(f"{url} -> Reachable ✅")
                return url
            else:
                print(f"{url} -> Responded with status code {response.status_code} ❌")
        except requests.exceptions.RequestException as e:
            print(f"{url} -> Connection failed: {e} ❌")
    
    raise ValueError("No valid MLflow URLs found. Please check your configuration.")
    
