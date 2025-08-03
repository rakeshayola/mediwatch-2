#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Script to deploy the best trained model from an MLflow experiment.

This script performs the following steps:
1. Initializes logging and loads configuration settings.
2. Sets the MLflow tracking URI using validated URLs.
3. Retrieves the 'mediwatch_model_evaluation' experiment from MLflow.
4. Searches for finished runs and selects the best run based on ROC AUC metric.
5. Loads the best model using the appropriate flavor (scikit-learn or XGBoost).
6. Saves the loaded model locally using joblib.
7. Optionally registers the best model in MLflow Model Registry.

Raises:
    ValueError: If the experiment is not found or the model flavor is unsupported.

Dependencies:
    - mlflow
    - joblib
    - common.config_loader.ConfigLoader
    - common.utils.init_logger
    - common.utils.get_valid_mlflow_urls
"""




import mlflow
import mlflow.sklearn
import mlflow.xgboost
import joblib
import os
from mlflow.models import Model
from common.config_loader import ConfigLoader
from common.utils import init_logger
from common.utils import get_valid_mlflow_urls

logger = init_logger(__name__)
logger.info("Starting deploy model script...")

# Load config
loader = ConfigLoader()
config = loader.get()
output_path = config.output_path
file_name = config.model_file

# Set MLflow tracking URI
mlflow.set_tracking_uri(get_valid_mlflow_urls())


# Get experiment
experiment = mlflow.get_experiment_by_name("mediwatch_model_evaluation")
if experiment is None:
    logger.error("Experiment 'mediwatch_model_evaluation' not found.")
    raise ValueError("Experiment not found.")

# Get best run by ROC AUC
runs = mlflow.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.roc_auc DESC"]
)

best_run = runs.iloc[0]
logger.info("best runs ", runs)
best_run_id = best_run.run_id
best_model_uri = f"runs:/{best_run_id}/model"

logger.info(f"Best run found: {best_run_id}  uri: {best_model_uri}")

# Get model flavor metadata
model_metadata = Model.load(best_model_uri)
flavors = model_metadata.flavors

# Load model based on flavor
if "sklearn" in flavors:
    model = mlflow.sklearn.load_model(best_model_uri)
    logger.info("Loaded model using sklearn flavor.")
elif "xgboost" in flavors:
    model = mlflow.xgboost.load_model(best_model_uri)
    logger.info("Loaded model using xgboost flavor.")
else:
    raise ValueError("Unsupported model flavor found in best run.")

# Save locally with joblib
os.makedirs(output_path, exist_ok=True)
joblib.dump(model, os.path.join(output_path, file_name))
print(f"🏆 Best model from run {best_run_id} saved as {file_name} in {output_path}")

# Optional: Register the model
mlflow.register_model(best_model_uri, "BestClassifier")
