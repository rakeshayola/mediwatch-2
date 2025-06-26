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

DEPLOY_DIR := /var/mw/airflow_dags
DEV_DIR := /opt/airflow/dags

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
	sudo cp airflow_dags/*.py $(DEPLOY_DIR)
	sudo cp airflow_dags/scripts/*.py $(DEPLOY_DIR)/scripts/
	sudo cp airflow_dags/config/*.yaml $(DEPLOY_DIR)/config/
	sudo cp notebooks/*.ipynb $(DEPLOY_DIR)/notebooks/
	sudo chmod 775 -R $(DEPLOY_DIR)

create-dir:
	sudo mkdir -p $(DEPLOY_DIR)
	sudo mkdir -p $(DEPLOY_DIR)/scripts/
	sudo mkdir -p $(DEPLOY_DIR)/notebooks/
	sudo mkdir -p $(DEPLOY_DIR)/output/
	sudo mkdir -p $(DEPLOY_DIR)/logs/
	sudo mkdir -p $(DEPLOY_DIR)/data/
	sudo mkdir -p $(DEPLOY_DIR)/config/

dev-copy-file: dev-create-dir
	sudo cp airflow_dags/*.py $(DEV_DIR)
	sudo cp airflow_dags/scripts/*.py $(DEV_DIR)/scripts/
	sudo cp airflow_dags/config/*.yaml $(DEV_DIR)/config/
	sudo cp notebooks/*.ipynb $(DEV_DIR)/notebooks/
	sudo chmod 777 -R $(DEV_DIR)

dev-create-dir:
	sudo mkdir -p $(DEV_DIR)
	sudo mkdir -p $(DEV_DIR)/scripts/
	sudo mkdir -p $(DEV_DIR)/notebooks/
	sudo mkdir -p $(DEV_DIR)/output/
	sudo mkdir -p $(DEV_DIR)/logs/
	sudo mkdir -p $(DEV_DIR)/data/
	sudo mkdir -p $(DEV_DIR)/config/


# build api

# Configurable variables
API_IMAGE_NAME := mediwatch-rest-api
API_VALUES_FILE := ./api/config/values.yaml
API_TAG := $(API_IMAGE_NAME):$(VERSION)

# Build the Docker image
all-api: build-api load-api install-api
	@echo "All tasks completed."

build-api: 
	@echo "Building Docker image $(API_TAG)..."
	docker build -t $(API_TAG) -f api/Dockerfile .
	
load-api: 
	@echo "Loading Docker image $(API_TAG) to Minikube..."
	minikube image load $(API_TAG)

install-api:
	@echo "Installing/Upgrading Helm chart..."
	kubectl apply -f ./api/config/pv-api.yaml
	kubectl create namespace mediwatch || true
	@echo "Installing/Upgrading Helm chart for Mediwatch API..."
	@echo "Using image name: $(API_TAG)"
	helm upgrade --install mediwatchapi ./api/config --namespace mediwatch  -f $(API_VALUES_FILE) --set images.tag=$(VERSION)

.PHONY: build-api install-api load-api mae


# Configurable variables
UI_IMAGE_NAME := mediwatch-ui
UI_VALUES_FILE := ./ui/config/values.yaml
UI_TAG := $(UI_IMAGE_NAME):$(VERSION)
# Build the Docker image
all-ui: build-ui load-ui install-ui
	@echo "All tasks completed."

build-ui: 
	@echo "Building Docker image $(UI_TAG)..."
	docker build -t $(UI_TAG) -f ui/Dockerfile .
	
load-ui: 
	@echo "Loading Docker image $(UI_TAG) to Minikube..."
	minikube image load $(UI_TAG)

install-ui:
	@echo "Installing/Upgrading Helm chart..."
	kubectl create namespace mediwatch || true
	@echo "Installing/Upgrading Helm chart for Mediwatch UI..."
	@echo "Using image name: $(API_TAG)"
	helm upgrade --install mediwatchui ./ui/config --namespace mediwatch  -f $(UI_VALUES_FILE) --set images.tag=$(VERSION)

# Clean up
uninstall-mw:
	@echo "Removing image"
	-helm uninstall mediwatchapi --namespace mediwatch  
	-helm uninstall mediwatchui --namespace mediwatch  
	- minikube image rm docker.io/library/mediwatch-rest-api:${VERSION}
	- minikube image rm docker.io/library/mediwatch-ui:${VERSION}

.PHONY: build-ui install-ui load-ui uninstall-mw