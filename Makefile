# Configurable variables
IMAGE_NAME := my-airflow-mlflow
VERSION ?= latest
VALUES_FILE := config/airflow/values.yaml
TAG := $(IMAGE_NAME):$(VERSION)

PYTHON_VERSION := 3.12.9
PYTHON_BIN := python3.12
VENV_DIR := .venv
VENV_BIN := $(VENV_DIR)/bin
PIP := $(VENV_BIN)/pip

.PHONY: psetup pclean pactivate

psetup:
	@echo "Checking if $(PYTHON_BIN) is installed..."
	@which $(PYTHON_BIN) || (echo "❌ $(PYTHON_BIN) not found. Please install it using apt." && exit 1)
	@echo "Creating virtual environment..."
	$(PYTHON_BIN) -m venv $(VENV_DIR)
	@echo "Installing dependencies from requirements.txt..."
	$(PIP) install --upgrade pip
	$(PIP) install -r config/airflow/requirements.txt
	@echo "Setup complete. Run 'make activate' to activate."

pactivate: 
	@echo "To activate the virtual environment:"
	@echo "source $(VENV_DIR)/bin/activate"

pclean:
	rm -rf $(VENV_DIR)
	@echo "🧹 Removed virtual environment."



# Default target
all: build push helm
	@echo "All tasks completed."

# Build the Docker image
build: 
	@echo "Building Docker image $(TAG)..."
	docker build -t $(TAG) -f config/airflow/Dockerfile .

# Push to Minikube (no actual push needed — Minikube uses local Docker registry)
push: 
	@echo "Pushing Docker image $(TAG) to Minikube..."
	minikube image load $(TAG)
	

helm:
	@echo "Installing/Upgrading Helm chart..."
	helm upgrade --install airflow apache-airflow/airflow  --namespace airflow  -f $(VALUES_FILE) --set images.airflow.tag=$(VERSION)

# Clean up
clean:
	@echo "Removing image $(TAG)..."
	docker rmi $(TAG)

copy-file: create-dir
	sudo cp airflow_dags/*.py /var/mw/airflow_dags/
	sudo cp airflow_dags/scripts/*.py /var/mw/airflow_dags/scripts/
	#sudo cp airflow_dags/config/*.yaml /var/mw/airflow_dags/config/
	sudo cp notebooks/*.ipynb /var/mw/airflow_dags/notebooks/
	sudo chmod 775 -R /var/mw/airflow_dags/

create-dir:
	sudo mkdir -p /var/mw/airflow_dags/
	sudo mkdir -p /var/mw/airflow_dags/scripts/
	sudo mkdir -p /var/mw/airflow_dags/notebooks/
	sudo mkdir -p /var/mw/airflow_dags/output/
	sudo mkdir -p /var/mw/airflow_dags/logs/
	sudo mkdir -p /var/mw/airflow_dags/data/
	sudo mkdir -p /var/mw/airflow_dags/config/


.PHONY: all build push helm clean psetup pclean
