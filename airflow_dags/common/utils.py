import logging
import logging.config
import yaml
import os
import sys
import argparse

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
    
