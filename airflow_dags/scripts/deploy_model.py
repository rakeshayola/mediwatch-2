# Upload to model registry or deploy to REST API
import mlflow
import joblib
from common.config_loader import ConfigLoader
from common.utils import init_logger

logger = init_logger(__name__)
logger.info("Starting model evaluation script...")

# Your ingestion logic here
loader = ConfigLoader()
config = loader.get()
output_path = config.output_path
file_name = config.model_file

client = mlflow.tracking.MlflowClient(tracking_uri="http://mlflow.mlflow.svc.cluster.local")  # Update this if needed
# Get the experiment
experiment = mlflow.get_experiment_by_name("mediwatch_model_evaluation")  # Adjust if needed

# Find best run
runs = mlflow.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.roc_auc DESC"]
)

best_run = runs.iloc[0]
best_run_id = best_run.run_id
best_model_uri = f"runs:/{best_run_id}/model"

# Load and save best model locally
model = mlflow.sklearn.load_model(best_model_uri)
joblib.dump(model, f"{output_path}{file_name}")
print(f"🏆 Best model from run {best_run_id} saved as {file_name} in {output_path}")

# Optional: Register model
mlflow.register_model(best_model_uri, "BestClassifier")

