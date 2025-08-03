# Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Module for loading and managing application configuration from YAML files.
Classes:
    SimpleConfig: Dataclass representing configuration parameters.
    ConfigLoader: Loads configuration based on environment and allows overrides.
Functions:
    load_yaml_config(env: str = 'prd', path: str = '/opt/airflow/dags/') -> dict:
        Loads YAML configuration file for the specified environment.
Usage:
    - Use ConfigLoader to load and access configuration as a SimpleConfig object.
    - Override configuration values using the override method.
Raises:
    FileNotFoundError: If the specified configuration file does not exist.
"""



import os
import yaml
from dataclasses import dataclass

# ----------------------------
# Configuration Classes
# ----------------------------
@dataclass
class SimpleConfig:
    data_path: str
    scripts_path: str
    notebook_path:  str
    output_path:  str
    data_file: str
    clean_data_file: str
    final_data_file: str
    new_data_file: str
    model_file: str  
    model_name: str
    user_input_file: str
    
# Load YAML configuration file for the specified environment
def load_yaml_config(env: str = 'prd', path:str = '/opt/airflow/dags/') -> dict:
    path = f"{path}config/config.{env}.yaml"
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing config: {path}")
    with open(path, "r") as f:
        return yaml.safe_load(f)

# ConfigLoader class to manage configuration loading and overrides
class ConfigLoader:
    def __init__(self, env_var: str = "APP_ENV", default_env: str = "prd"):
        self.env = os.getenv(env_var, default_env)
        raw = load_yaml_config(self.env)
        self.config = SimpleConfig(**raw)

    def override(self, updates: dict):
        for k, v in updates.items():
            if hasattr(self.config, k):
                setattr(self.config, k, v)

    def get(self) -> SimpleConfig:
        return self.config
