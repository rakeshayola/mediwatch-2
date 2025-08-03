#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
This script evaluates machine learning models for classification using scikit-learn and XGBoost, with experiment tracking and logging via MLflow.
Main Steps:
- Loads configuration and dataset, checks for missing or invalid values.
- Merges additional user inference data if available.
- Preprocesses features and target, ensuring numeric types and valid column names.
- Splits data into training and test sets, binarizes target for multi-class ROC AUC.
- Defines model configurations for RandomForest and XGBoost with hyperparameter grids.
- Trains models using GridSearchCV, evaluates performance (ROC AUC), and logs results to MLflow.
- Logs model artifacts, signatures, and evaluation metrics for reproducibility and further analysis.
Functions:
    merge_user_inference_data(base_X, base_y, data_path, file_name, logger):
        Loads and merges user inference data into base training data, handling missing files and invalid formats.
Requirements:
- Data files specified in configuration must exist and be clean of invalid values ('?').
- User inference data (if present) must contain 'admited_value' column and valid numeric features.
- MLflow tracking server must be accessible via URLs provided in configuration.
Raises:
- ValueError: If invalid data is detected (e.g., columns with '?', missing target column, non-numeric features).
Logging:
- Uses a custom logger for status updates, warnings, and errors throughout the workflow.
"""

import os
import mlflow
import mlflow.sklearn
import mlflow.xgboost
import mlflow.pyfunc
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import label_binarize
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb
from mlflow.models.signature import infer_signature
from common.config_loader import ConfigLoader
from common.utils import init_logger
from common.utils import get_valid_mlflow_urls

logger = init_logger(__name__)
logger.info("Starting model evaluation script...")

# Load configuration and data
loader = ConfigLoader()
config = loader.get()
data_path = config.data_path
data_file = config.final_data_file


def merge_user_inference_data(base_X: pd.DataFrame, base_y: pd.Series, data_path: str, file_name: str, logger) -> tuple[pd.DataFrame, pd.Series]:
    """
    Loads and merges user inference data into base training data.
    
    Parameters:
        base_X (pd.DataFrame): Original feature dataframe
        base_y (pd.Series): Original target series
        data_path (str): Path where user_int.csv is located
        file_name (str): File name of the user inference data (e.g., 'user_int.csv')
        logger: Logger for status messages

    Returns:
        Tuple of (merged_X, merged_y)
    """
    user_int_path = os.path.join(data_path, file_name)

    if not os.path.exists(user_int_path):
        logger.warning(f"User inference file not found at {user_int_path}. Skipping merge.")
        return base_X, base_y

    try:
        user_df = pd.read_csv(user_int_path)
    except Exception as e:
        logger.error(f"Failed to read user inference file: {e}")
        return base_X, base_y

    if 'admited_value' not in user_df.columns:
        logger.error("'admited_value' column missing in user inference data.")
        return base_X, base_y

    # Clean and validate user data
    user_df.columns = user_df.columns.str.replace(r"[^\w]", "_", regex=True)
    user_df = user_df.replace('?', pd.NA).dropna()

    try:
        X_user = user_df.drop(columns=['admited_value']).astype(float)
        y_user = user_df['admited_value']
    except Exception as e:
        logger.error(f"Failed to process user inference data: {e}")
        return base_X, base_y

    merged_X = pd.concat([base_X, X_user], ignore_index=True)
    merged_y = pd.concat([base_y, y_user], ignore_index=True)

    logger.info(f"Merged user inference data: {X_user.shape[0]} records added.")
    return merged_X, merged_y



df = pd.read_csv(os.path.join(data_path, data_file))
columns_with_question = df.columns[(df == '?').any()].tolist()
if len(columns_with_question) > 0:
    logger.info(f"Columns with '?': {columns_with_question}")
    raise  ValueError("columns with '?' found in the dataset.") 

# Features and target
X = df.drop(columns=['admited_value'])
X = X.astype(float) # Convert all columns to float, handling non-numeric gracefully
y = df['admited_value']

X, y = merge_user_inference_data(X, y, config.data_path, "users_inputs.csv", logger)

# Clean column names
X.columns = X.columns.str.replace(r"[^\w]", "_", regex=True)

# Train/Test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

ml_eval = X_test.copy()
ml_eval['admited_value'] = y_test 

# Check if the target column exists and is not all null
if "admited_value" not in ml_eval.columns:
    raise ValueError("Target column 'admited_value' is missing in the evaluation dataset.")

if ml_eval["admited_value"].isnull().all():
    raise ValueError("'admited_value' column contains only null values.")

if ml_eval["admited_value"].isna().all():
    raise ValueError("'admited_value' column contains only NaN values.")

non_numeric_cols = X_test.select_dtypes(exclude=["int64", "float64"]).columns.tolist()
if len(non_numeric_cols) > 0:
    raise ValueError(f"Non-numeric columns found in test set: {non_numeric_cols}")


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
        }
    }
}

# Set up MLflow
mlflow.set_tracking_uri(get_valid_mlflow_urls())
mlflow.set_experiment("mediwatch_model_evaluation")
mlflow.sklearn.autolog()
mlflow.xgboost.autolog()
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

        # Signature and input example
        signature = infer_signature(X_test, y_pred)
        input_example = X_test.iloc[:5]

        # Log model

        if model_name == "XGBoost":
            mlflow.xgboost.log_model(
                best_model,
                name="model",
                signature=signature,
            )
        else:   
            mlflow.sklearn.log_model(
                best_model,
                name="model",
                signature=signature,
            )

        model_uri = f"runs:/{mlflow.active_run().info.run_id}/model"
        eval_result = mlflow.evaluate(
             model=model_uri,
            data=ml_eval,
            targets="admited_value",
            model_type="classifier",
            evaluator_config={"label_list": sorted(y.unique())}
        )
        logger.info(f"Logged {model_name} with ROC AUC: {roc_auc}")
