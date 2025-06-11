import mlflow
import mlflow.sklearn
import mlflow.xgboost
import mlflow.pyfunc
import pandas as pd
from mlflow import register_model
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import roc_auc_score, roc_curve, auc
from sklearn.preprocessing import label_binarize
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb
from common.config_loader import ConfigLoader
from common.utils import init_logger
import os

logger = init_logger(__name__)
logger.info("Starting model evaluation script...")

# Load configuration and data
loader = ConfigLoader()
config = loader.get()
data_path = config.data_path
data_file = config.final_data_file

df = pd.read_csv(os.path.join(data_path, data_file))
columns_with_question = df.columns[(df == '?').any()].tolist()
print("Columns with '?':", columns_with_question)

# Features and target
X = df.drop(columns=['diag_group', 'admited_value'])
y = df['admited_value']

# Clean column names
X.columns = X.columns.str.replace(r"[^\w]", "_", regex=True)

# Train/Test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

ml_eval = X_test.copy()
ml_eval['admited_value'] = y_test 

# Binarize for multi-class ROC AUC
y_test_bin = label_binarize(y_test, classes=sorted(y.unique()))

# Model configurations
model_configs = {
    "RandomForest": {
        "model_class": RandomForestClassifier,
        "params": {
            "n_estimators": [50, 100],
            "max_depth": [3, 5, None],
            "random_state": [42]
        }
    },
    "XGBoost": {
        "model_class": xgb.XGBClassifier,
        "params": {
            "n_estimators": [50, 100],
            "max_depth": [3, 5],
            "eval_metric": ["logloss"],
            "random_state": [42],
            "use_label_encoder": [False]
        }
    }
}

# Set up MLflow
mlflow.set_tracking_uri("http://mlflow.local")
#mlflow.set_tracking_uri("http://mlflow.mlflow.svc.cluster.local")
mlflow.set_experiment("mediwatch_model_evaluation")

# Train, evaluate, and log each model
for model_name, cfg in model_configs.items():
    model_cls = cfg["model_class"]
    param_grid = cfg["params"]

    with mlflow.start_run(run_name=model_name):
        mlflow.set_tag("model_name", model_name)

        grid = GridSearchCV(model_cls(), param_grid, scoring='f1_macro', cv=3)
        grid.fit(X_train, y_train)

        best_model = grid.best_estimator_
        y_pred = best_model.predict(X_test)
        y_proba = best_model.predict_proba(X_test)
        roc_auc = roc_auc_score(y_test_bin, y_proba, average='macro', multi_class='ovr')

        mlflow.log_params(grid.best_params_)
        mlflow.log_metric("roc_auc", roc_auc)

        
        # Your logged model URI
        model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
        # Register it under a name (creates new or new version)
        result = mlflow.register_model(model_uri=model_uri, name="mediwatch-classifier")
        print(f"Model registered as: {result.name}, version: {result.version}")

        if model_name == "XGBoost":
            mlflow.xgboost.log_model(best_model, artifact_path="model")
        else:
            mlflow.sklearn.log_model(best_model, artifact_path="model")

        # Load it back as a pyfunc model
        logged_model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
        pyfunc_model = mlflow.pyfunc.load_model(logged_model_uri)

        # Evaluate using mlflow.evaluate
        eval_result = mlflow.evaluate(
            model=pyfunc_model,
            data=ml_eval,
            targets="admited_value",
            model_type="classifier",
            evaluators=["default"]
        )

        logger.info(f"Logged {model_name} with ROC AUC: {roc_auc}")
