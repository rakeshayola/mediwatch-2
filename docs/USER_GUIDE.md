# Mediwatch — Developer Guide

© 2025 Rakesh Ayolasomyajul · Licensed under the MIT License.  
Last updated: 2025-08-08

> **Purpose**: This guide documents the full developer workflow for the Mediwatch project — provisioning a local MLOps stack on Kubernetes (MicroK8s), running data and model pipelines with Airflow, tracking experiments and models in MLflow, deploying the best model, and serving predictions via a FastAPI API. It also explains how to re-run the entire pipeline or individual tasks.

---

## Table of Contents
- [1. System Overview](#1-system-overview)
- [2. Requirements](#2-requirements)
- [3. Repository Layout](#3-repository-layout)
- [4. Bootstrap & Installation](#4-bootstrap--installation)
- [5. Services & Access](#5-services--access)
- [6. Configuration](#6-configuration)
- [7. Orchestration: Airflow DAGs](#7-orchestration-airflow-dags)
- [8. API (FastAPI) Reference](#8-api-fastapi-reference)
- [9. Model Lifecycle with MLflow](#9-model-lifecycle-with-mlflow)
- [10. Re-running Pipelines & Tasks](#10-re-running-pipelines--tasks)
- [11. Troubleshooting](#11-troubleshooting)
- [12. Maintenance & Cleanup](#12-maintenance--cleanup)
- [Appendix A. Example Commands](#appendix-a-example-commands)

---

## 1. System Overview

Mediwatch provisions a **local MLOps environment** on **Ubuntu** using **MicroK8s**. It installs and wires up:

- **Airflow** (DAG orchestration) — runs data prep, evaluation, and deployment pipelines.
- **MLflow** (experiments + Model Registry) — tracks runs, metrics (ROC AUC), artifacts, and registers the best model.
- **FastAPI** (serving) — serves prediction endpoints using models loaded from the MLflow Model Registry.
- **Jenkins** (optional CI/CD) — for image builds and deployments.
- **Container Registry** — MicroK8s built-in registry exposed at `registry.local:32000`.

### High-level Architecture

```mermaid
graph LR
  Dev[Developer] -->|bootstrap_mk8s.sh| Mk8s[MicroK8s Cluster]
  subgraph Mk8s Namespaces
    A[Airflow] -->|triggers scripts| S[S3-like PV / data]
    A --> ML[MLflow]
    A -->|register best| MR[(MLflow Model Registry)]
    API[FastAPI API] --> MR
    J[Jenkins]
  end
  Dev -->|kubectl/helm/make| Mk8s
  Dev -->|HTTP| API
  Dev -->|UI| A
  Dev -->|UI| ML
  Dev -->|UI| J
```

---

## 2. Requirements

**OS**: Ubuntu (script enforces)  
**Recommended**: 4+ CPU cores, 16GB RAM, 30GB+ free disk (for images, volumes, artifacts).  
**Tools installed by the bootstrap**: Docker, MicroK8s (1.29), kubectl, Helm 3.

> Note: If you’re not on Ubuntu, use a VM. The bootstrap exits on non-Ubuntu systems.

---

## 3. Repository Layout

```
mediwatch-2/
  airflow_dags/           # DAGs, scripts, config, utils
  api/                    # FastAPI inference service + Helm chart
  config/                 # Cluster-wide manifests (MLflow, Jenkins, registry, certs)
  ui/                     # Streamlit UI (optional)
  Makefile                # Helper targets (Airflow installs, copies)
  bootstrap_mk8s.sh       # One-shot installer/cleanup
  README.md               # Project overview
```
*(Tree truncated for brevity.)*

---

## 4. Bootstrap & Installation

The installer script **`bootstrap_mk8s.sh`** sets up everything end-to-end.

### 4.1 Run Installer

```bash
# from repo root
chmod +x bootstrap_mk8s.sh
./bootstrap_mk8s.sh install
```

What it does (abridged):
- Installs **Docker** and **MicroK8s 1.29**, adds your user to `docker` and `microk8s` groups.
- Enables MicroK8s add-ons: `dns`, `storage`, `ingress`, `registry`, `metrics-server`.
- Installs **kubectl** and **Helm 3**.
- Deploys **Airflow** (Helm), copies DAGs and assets (via `make` targets).
- Deploys **MLflow** (Helm) and exposes `mlflow.local`.
- Deploys **Jenkins** (Helm) and exposes `jenkins.local`.
- Configures local registry **`registry.local:32000`** and verifies it’s reachable.
- Adds host entries for `airflow.local`, `mlflow.local`, `jenkins.local`.

> **Important:** After the script adds you to `docker`/`microk8s` groups, you may need to refresh your shell:
> ```bash
> newgrp microk8s
> newgrp docker
> # then rerun
> ./bootstrap_mk8s.sh install
> ```

### 4.2 Cleanup

```bash
./bootstrap_mk8s.sh cleanup
```
Removes MicroK8s, Docker, host entries, and workspace artifacts.

---

## 5. Services & Access

- **Airflow**: http://airflow.local/  \  Namespace: `airflow`
- **MLflow**:  http://mlflow.local/   \  Namespace: `mlflow`
- **Jenkins**: http://jenkins.local/  \  Namespace: `jenkins`
- **Registry**: `http://registry.local:32000` (MicroK8s local registry)

```bash
# basic health
kubectl get pods -A
kubectl -n airflow get pods
kubectl -n mlflow get pods
kubectl -n jenkins get pods
```

---

## 6. Configuration

### 6.1 Airflow DAG Config

DAGs read config via `ConfigLoader` → `airflow_dags/config/config.<env>.yaml`.  
Default env var: `APP_ENV=prd` (falls back to `prd` if unset).

Key paths from `config.prd.yaml`:
- `data_path`: `/opt/airflow/dags/data/`
- `scripts_path`: `/opt/airflow/dags/scripts/`
- `notebook_path`: `/opt/airflow/dags/notebooks/`
- `output_path`: `/opt/airflow/dags/output/`
- Filenames: `diabetic_data.csv`, `diabetic_data_c.csv`, `diabetic_data_f.csv`, `diabetic_model.pkl`, etc.

### 6.2 API (FastAPI) Config

The API loads models from the **MLflow Model Registry** using environment variables (set via Helm values):
- `MODEL_NAME` (default: `BestClassifier`)
- `MODEL_VERSION` (e.g., `1`)

These are templated in `api/config/templates/deployment.yaml` via `api/config/values.yaml`.

The API also auto-detects an MLflow Tracking URI using a small probe to either
`http://mlflow.mlflow.svc.cluster.local` **or** `http://mlflow.local` (see `common.utils.get_valid_mlflow_urls`).

---

## 7. Orchestration: Airflow DAGs

### Pipeline Flow (Detailed)

```mermaid
flowchart LR
  A[download_data] --> B[clean_up_data]
  B --> C[model_ready_model]
  C --> D[evaluate_model]
  D -->|best by ROC AUC| E[(Register: BestClassifier)]
  E --> F[API loads models:/BestClassifier/<VERSION>]
```


**`data_pipeline_dag`**  
_Defined in `airflow_dags/data_pipeline.py`_

Tasks: `clean_up_data, download_data, model_ready_model`

**`model_deploy_pipeline_dag`**  
_Defined in `airflow_dags/model_deploy_pipeline.py`_

Tasks: `deploy_model`

**`model_evaluate_pipeline_dag`**  
_Defined in `airflow_dags/model_evaluvate_pipeline.py`_

Tasks: `model_ready_model`

**`data_pipeline_dag`**  
_Defined in `airflow_dags/data_pipeline.py`_

Tasks: `clean_up_data, download_data, model_ready_model`

**`model_deploy_pipeline_dag`**  
_Defined in `airflow_dags/model_deploy_pipeline.py`_

Tasks: `deploy_model`

**`model_evaluate_pipeline_dag`**  
_Defined in `airflow_dags/model_evaluvate_pipeline.py`_

Tasks: `model_ready_model`


### What the scripts do

- **`download_data.py`** — Pulls raw dataset, unzips, writes `{{data_path}}/{{data_file}}`.
- **`cleanup_data.py`** — Cleans/normalizes columns; writes `{{clean_data_file}}`.
- **`hot_encode_data.py`** — Encodes categoricals and prepares features; writes `{{final_data_file}}`.
- **`evaluate_model.py`** — Trains/evaluates multiple models (e.g., RandomForest, XGBoost), logs metrics (ROC AUC) and artifacts to MLflow, and records the model signature.
- **`deploy_model.py`** — Queries MLflow runs, selects the best run by ROC AUC, loads the model, saves a local copy, and **registers** it in the **Model Registry** as `BestClassifier`.


> Task wiring: `data_pipeline_dag`: `download_data → clean_up_data → model_ready_model`  
> `model_evaluate_pipeline_dag`: runs `evaluate_model.py`  
> `model_deploy_pipeline_dag`: runs `deploy_model.py`

---

## 8. API (FastAPI) Reference

Base URL **(inside cluster)**: `http://<service-name>.<namespace>.svc.cluster.local`  
Base URL **(NodePort/Ingress)**: according to your Helm values (default containerPort `5000`).

### 8.1 Endpoints

| Method | Path | Handler |
|---|---|---|
| GET | `/model_versions` | `list_model_versions` |
| POST | `/set_model_version` | `set_model_version` |
| POST | `/predict` | `predict` |
| GET | `/historic_data` | `get_historic_data` |
| DELETE | `/clear_history` | `clear_history` |
| GET | `/health` | `health_check` |
| GET | `/config` | `get_config` |
| GET | `/model_info` | `get_model_info` |
| GET | `/` | `root` |

### 8.2 `/predict`

- **Method**: `POST`
- **Body**: `InputData` (Pydantic). Fields include numeric counts, one-hot encoded age/race/gender flags, and diagnosis weights.
- **Response**:
  ```json
  {
    "prediction": [1, 0],
    "summary": ["Returning", "New"]
  }
  ```

**InputData fields (partial)**:
```
- time_in_hospital: int
- number_outpatient: int
- number_emergency: int
- number_inpatient: int
- race_AfricanAmerican: bool
- race_Asian: bool
- race_Caucasian: bool
- race_Hispanic: bool
- race_Other: bool
- gender_Female: bool
- gender_Male: bool
- age_0_10: bool
- age_10_20: bool
- age_20_30: bool
- age_30_40: bool
- age_40_50: bool
- age_50_60: bool
- age_60_70: bool
- age_70_80: bool
- age_80_90: bool
- age_90_100: bool
- change_Ch: bool
- change_No: bool
- diabetesMed_No: bool
- …
```
> The full model expects a **complete feature vector** matching training-time columns. See `api/app.py` → `InputData` for the exhaustive schema.

**Example request**:
```bash
curl -X POST http://<api-host>/predict \
  -H 'Content-Type: application/json' \
  -d '{
  "time_in_hospital": 4,
  "number_outpatient": 1,
  "number_emergency": 0,
  "number_inpatient": 0,
  "race_AfricanAmerican": false,
  "race_Asian": false,
  "race_Caucasian": true,
  "race_Hispanic": false,
  "race_Other": false,
  "gender_Female": true,
  "gender_Male": false,
  "age_30_40": false,
  "age_40_50": true,
  "age_50_60": false,
  "change_Ch": true,
  "change_No": false,
  "diabetesMed_No": false,
  "diabetesMed_Yes": true,
  "diag_circulatory": 1.0,
  "diag_respiratory": 0.0,
  "diag_digestive": 0.0,
  "diag_diabetes": 0.0,
  "diag_injury": 0.0,
  "diag_musculoskeletal": 0.0,
  "diag_genitourinary": 0.0,
  "diag_neoplasms": 0.0,
  "diag_other": 0.0
}'
```

### 8.3 Model Management

- **`GET /model_versions`** — list available versions for the configured `MODEL_NAME`.
- **`POST /set_model_version?version=N`** — hot-swap the active model version (threads-safe guarded).
- **`GET /model_info`** — returns active `model_name`, `model_version`, and load status.
- **`GET /health`** — basic health check.
- **`GET /config`** — view resolved config paths.
- **`GET /historic_data`**, **`DELETE /clear_history`** — inspect/reset in-process prediction history.

---

## 9. Model Lifecycle with MLflow

1. **Experiment Tracking** — `evaluate_model.py` logs runs to MLflow (metrics, params, artifacts, signature).
2. **Select Best Run** — by **ROC AUC** (see `deploy_model.py`).
3. **Register** — model is registered to Model Registry as **`BestClassifier`**.
4. **Serve** — API loads `models:/BestClassifier/<MODEL_VERSION>` (from Helm values) via MLflow **pyfunc**.

Access the MLflow UI at **`http://mlflow.local/`** to inspect runs, compare metrics, and manage registered models.

---

## 10. Re-running Pipelines & Tasks

### Option A — Airflow UI
1. Open **http://airflow.local/**
2. Enable DAGs: `data_pipeline_dag`, `model_evaluate_pipeline_dag`, `model_deploy_pipeline_dag`.
3. **Trigger** runs from the UI. Use Graph view to re-run individual tasks.

### Option B — Airflow CLI (inside webserver pod)
```bash
# exec into webserver
POD=$(kubectl -n airflow get pod -l component=webserver -o jsonpath="{{.items[0].metadata.name}}")
kubectl -n airflow exec -it "$POD" -- bash

# list DAGs
airflow dags list

# trigger entire pipeline
airflow dags trigger data_pipeline_dag
airflow dags trigger model_evaluate_pipeline_dag
airflow dags trigger model_deploy_pipeline_dag

# re-run a single task (example)
airflow tasks run data_pipeline_dag clean_up_data $(date -u +"%Y-%m-%dT%H:%M:%S%z")
```

### Option C — Run scripts directly (debugging)
```bash
# inside an Airflow worker/webserver container
python /opt/airflow/dags/scripts/download_data.py
python /opt/airflow/dags/scripts/cleanup_data.py
python /opt/airflow/dags/scripts/hot_encode_data.py
python /opt/airflow/dags/scripts/evaluate_model.py
python /opt/airflow/dags/scripts/deploy_model.py
```

---

## 11. Troubleshooting

- **Script says non-Ubuntu** — Use Ubuntu; the installer hard-checks `/etc/os-release`.
- **Permissions / group membership** — Run `newgrp microk8s && newgrp docker` and re-run install.
- **Registry not responding** — Check: `microk8s kubectl logs -n container-registry -l app=registry` and curl `http://registry.local:32000/v2/_catalog`.
- **Airflow pods not Ready** — `kubectl -n airflow get pods -w`, inspect logs (`kubectl -n airflow logs <pod>`).
- **MLflow unreachable from API** — ensure `mlflow.local` or `mlflow.mlflow.svc.cluster.local` resolves; see `get_valid_mlflow_urls`.
- **API fails at startup** — Ensure `MODEL_NAME` and `MODEL_VERSION` are set (see `api/config/values.yaml`). Confirm the target version exists in Model Registry.
- **403/401 to registry** — local MicroK8s registry is HTTP; ensure Docker daemon trusts it if pushing from host.

---

## 12. Maintenance & Cleanup

- **Upgrade charts**: `helm repo update` then `helm upgrade ...` for Airflow/MLflow/API/Jenkins as needed.
- **Backups**: Persist volumes are defined in `config/*/pv-*.yaml`. Snapshot PVs for MLflow artifacts and Airflow DAGs as required.
- **Full reset**: `./bootstrap_mk8s.sh cleanup`

---

## Appendix A. Example Commands

### Docker build & push to local registry
```bash
docker build -t registry.local:32000/mediwatch-rest-api:latest ./api
docker push registry.local:32000/mediwatch-rest-api:latest
```

### Deploy API via Helm
```bash
helm upgrade --install mediwatchapi ./api/config -n default \
  --set image.repository=registry.local:32000/mediwatch-rest-api \
  --set image.tag=latest \
  --set env.MODEL_NAME=BestClassifier \
  --set env.MODEL_VERSION=1
```

### Verify API
```bash
kubectl get svc
curl http://<node-ip>:<nodeport>/health
```

---

**Questions or contributions?** Open issues or PRs in this repo.
