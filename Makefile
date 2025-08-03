
#Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
# Makefile for Mediwatch project
# This Makefile provides targets for setting up a Python virtual environment,
# copying files to deployment directories, building and deploying Airflow, Mediwatch API, and
# Mediwatch UI using Docker and Helm, and managing Jenkins backups and restores.
# It also includes targets for cleaning up the environment and managing dependencies.
# This Makefile is designed to be used in a Linux environment with Docker, Helm, and Kubernetes.
# It assumes that the user has the necessary permissions to run Docker and Helm commands.
# The Makefile is structured to allow for easy customization of variables such as image names, versions, and deployment directories.
# It also includes targets for managing Python dependencies and virtual environments.

VERSION ?= latest
LOCAL_REGISTRY ?= localhost:32000
PYTHON_VERSION := 3.12.9
PYTHON_BIN := python3.12
VENV_DIR := .venv
VENV_BIN := $(VENV_DIR)/bin
PIP := $(VENV_BIN)/pip

DEPLOY_DIR := /var/mw/airflow_dags
DEPLOY_DIR_ML := /var/mw/mlartifacts
DEV_DIR := /opt/airflow/dags
RMI := sudo microk8s ctr images rm 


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

# #########################################################################
# General targets
# #########################################################################

copy-file: create-dir
	sudo cp airflow_dags/*.py $(DEPLOY_DIR)
	sudo cp airflow_dags/scripts/*.py $(DEPLOY_DIR)/scripts/
	sudo cp airflow_dags/config/*.yaml $(DEPLOY_DIR)/config/
	sudo cp notebooks/*.ipynb $(DEPLOY_DIR)/notebooks/
	sudo chmod 775 -R $(DEPLOY_DIR)
	sudo chmod 775 -R $(DEPLOY_DIR_ML)

create-dir:
	sudo mkdir -p $(DEPLOY_DIR)
	sudo mkdir -p $(DEPLOY_DIR_ML)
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

check-local-registry:
		@echo "Checking if registry $(LOCAL_REGISTRY) is running..."
	@if curl -s http://$(LOCAL_REGISTRY)/v2/_catalog > /dev/null; then \
		echo "Registry $(LOCAL_REGISTRY) is running."; \
	else \
		echo "Error: Registry $(LOCAL_REGISTRY) is not accessible. Start the registry before pushing images."; \
		exit 1; \
	fi

# #########################################################################
# Airflow specific targets
# #########################################################################

# Configurable variables
AF_IMAGE_NAME := my-airflow-mlflow
AF_VALUES_FILE := config/airflow/values.yaml
AF_TAG := $(AF_IMAGE_NAME):$(VERSION)
AF_HELM_RELEASE := 1.16.0

all-airflow: build-airflow install-airflow
	@echo "All Airflow tasks completed."

# Build the Docker image
build-airflow: check-local-registry
	@echo "Building Docker image $(AF_TAG)..."
	docker build -t $(AF_TAG) -f config/airflow/Dockerfile .
	@echo "Pushing Docker image $(AF_TAG) to local registry..."
	docker tag  $(AF_TAG) $(LOCAL_REGISTRY)/$(AF_TAG)
	docker push $(LOCAL_REGISTRY)/$(AF_TAG)

install-airflow:
	@echo "Installing/Upgrading Helm chart..."
	helm upgrade --install airflow apache-airflow/airflow  --namespace airflow --version $(AF_HELM_RELEASE) -f $(AF_VALUES_FILE) --set image.airflow.tag=$(VERSION)

rmi-airflow:
	@echo "Removing image $(AF_TAG)..."
	- docker rmi $(AF_TAG)
	@echo "Removing image from local registry..."
	$(RMI) $(LOCAL_REGISTRY)/$(AF_TAG) || true
	

# Clean up
uninstall-airflow:
	@echo "Uninstalling Airflow..."
	helm uninstall airflow --namespace airflow
	@echo "Removing persistent volume claim..."
	kubectl delete pvc -n airflow --all || true
	@echo "Airflow uninstalled and PVCs removed."
	
.PHONY: build-airflow install-airflow rmi-airflow uninstall-airflow

# #########################################################################
# Mediwatch specific targets
# #########################################################################

# Configurable variables
API_IMAGE_NAME := mediwatch-rest-api
API_VALUES_FILE := ./api/config/values.yaml
API_TAG := $(API_IMAGE_NAME):$(VERSION)

build-api: 
	@echo "Building Docker image $(API_TAG)..."
	docker build -t $(API_TAG) -f api/Dockerfile .
	@echo "Pushing Docker image $(API_TAG) to local registry..."
	docker tag  $(API_TAG) $(LOCAL_REGISTRY)/$(API_TAG)
	docker push $(LOCAL_REGISTRY)/$(API_TAG)
		
install-api:
	@echo "Installing/Upgrading Helm chart..."
	kubectl create namespace mediwatch || true
	@echo "Creating persistent volume claim for Mediwatch API..."
	kubectl apply -f ./api/config/pv-api.yaml || true 
	@echo "Installing/Upgrading Helm chart for Mediwatch API..."
	@echo "Using image name: $(API_TAG)"
	helm upgrade --install mediwatchapi ./api/config --namespace mediwatch  -f $(API_VALUES_FILE) --set image.tag=$(VERSION)

rmi-api:
	@echo "Removing image $(API_TAG)..."
	docker rmi $(API_TAG)
	@echo "Removing image from local registry..."
	$(RMI) $(LOCAL_REGISTRY)/$(API_TAG) || true
	@echo "Image removed from local registry."


uninstall-api:
	@echo "Cleaning up Mediwatch API..."
	helm uninstall mediwatchapi --namespace mediwatch
	@echo "Removing persistent volume claim..."
	kubectl delete -f ./api/config/pv-api.yaml
	

.PHONY: build-api install-api rmi-api uninstall-api

# #########################################################################
# Mediwatch UI specific targets
# #########################################################################

# Configurable variables
UI_IMAGE_NAME := mediwatch-ui
UI_VALUES_FILE := ./ui/config/values.yaml
UI_TAG := $(UI_IMAGE_NAME):$(VERSION)
# Build the Docker image

build-ui: check-local-registry
	@echo "Building Docker image $(UI_TAG)..."
	docker build -t $(UI_TAG) -f ui/Dockerfile .
	@echo "Pushing Docker image $(UI_TAG) to local registry..."
	docker tag  $(UI_TAG) $(LOCAL_REGISTRY)/$(UI_TAG)
	docker push $(LOCAL_REGISTRY)/$(UI_TAG)

install-ui:
	@echo "Installing/Upgrading Helm chart..."
	kubectl create namespace mediwatch || true
	@echo "Installing/Upgrading Helm chart for Mediwatch UI..."
	@echo "Using image name: $(UI_TAG)"
	helm upgrade --install mediwatchui ./ui/config --namespace mediwatch  -f $(UI_VALUES_FILE) --set image.tag=$(VERSION)

# Clean up
rmi-ui:
	@echo "Removing image $(UI_TAG)..."
	docker rmi $(UI_TAG)
	@echo "Removing image from local registry..."
	$(RMI) $(LOCAL_REGISTRY)/$(UI_TAG) || true

uninstall-ui:
	@echo "Uninstalling Mediwatch UI..."
	helm uninstall mediwatchui --namespace mediwatch
	
.PHONY: build-ui install-ui rmi-ui uninstall-ui

# #########################################################################
# Jenkins specific targets
# #########################################################################

# Configurable variables

JENKINS_NAMESPACE ?= jenkins
JENKINS_POD ?= $(shell kubectl get pod -n $(JENKINS_NAMESPACE) -l app.kubernetes.io/component=jenkins-controller -o jsonpath='{.items[0].metadata.name}')
BACKUP_FILE ?= ./config/jenkins/jenkins_backup.tar.gz

.PHONY: jenkins-backup
jenkins-backup:
	@echo "Backing up Jenkins credentials and user configurations from pod: $(JENKINS_POD)"
	kubectl exec -n $(JENKINS_NAMESPACE) $(JENKINS_POD) -- \
		tar czvf /tmp/jenkins_creds_users_backup.tar.gz \
			-C /var/jenkins_home \
			credentials.xml \
			secrets \
			users \
			config.xml \
			jobs
	kubectl cp $(JENKINS_NAMESPACE)/$(JENKINS_POD):/tmp/jenkins_creds_users_backup.tar.gz $(BACKUP_FILE)
	kubectl exec -n $(JENKINS_NAMESPACE) $(JENKINS_POD) -- rm /tmp/jenkins_creds_users_backup.tar.gz
	@echo "Backup completed: $(BACKUP_FILE)"

JENKINS_NAMESPACE ?= jenkins
BACKUP_FILE ?= ./config/jenkins/jenkins_creds_users_backup.tar.gz
HELPER_POD_NAME ?= jenkins-restore-helper
HELPER_YAML ?= config/jenkins/restore-pod.yaml

.PHONY: jenkins-restore
jenkins-restore:
	@if [ ! -f $(BACKUP_FILE) ]; then \
		echo "Backup file $(BACKUP_FILE) not found. Please specify BACKUP_FILE=<file>."; \
		exit 1; \
	fi

	@echo "Scaling down Jenkins to 0 replicas..."
	kubectl scale statefulset jenkins -n $(JENKINS_NAMESPACE) --replicas=0
	kubectl wait --for=delete pod -l app.kubernetes.io/component=jenkins-controller -n $(JENKINS_NAMESPACE) --timeout=120s

	@echo "Applying restore helper pod YAML: $(HELPER_YAML)"
	kubectl apply -f $(HELPER_YAML)

	@echo "Waiting for restore helper pod to be ready..."
	kubectl wait --for=condition=Ready pod/$(HELPER_POD_NAME) -n $(JENKINS_NAMESPACE) --timeout=60s

	@echo "Installing tar inside the restore helper pod..."
	kubectl exec -n $(JENKINS_NAMESPACE) $(HELPER_POD_NAME) -- bash -c "apt-get update && apt-get install -y tar"

	@echo "Copying backup archive to the restore helper pod..."
	kubectl cp $(BACKUP_FILE) $(JENKINS_NAMESPACE)/$(HELPER_POD_NAME):/tmp/jenkins_creds_users_backup.tar.gz

	@echo "Extracting backup inside the restore helper pod..."
	kubectl exec -n $(JENKINS_NAMESPACE) $(HELPER_POD_NAME) -- bash -c "tar -xzvf /tmp/jenkins_creds_users_backup.tar.gz -C /var/jenkins_home"

	@echo "Cleaning up the restore helper pod..."
	kubectl delete -f $(HELPER_YAML)

	@echo "Scaling Jenkins back up to 1 replica..."
	kubectl scale statefulset jenkins -n $(JENKINS_NAMESPACE) --replicas=1


.PHONY: jenkins-admin
jenkins-admin:
	@echo "Get Jenkins admin password..."
	kubectl exec --namespace jenkins -it svc/jenkins -c jenkins -- /bin/cat /run/secrets/additional/chart-admin-password && echo


.PHONY: help
help:
	@echo "Available targets:"
	@echo "  psetup           Set up Python virtual environment"
	@echo "  pactivate        Show activation command for Python venv"
	@echo "  pclean           Remove Python virtual environment"
	@echo "  copy-file        Copy files to deployment directory"
	@echo "  create-dir       Create deployment directories"
	@echo "  dev-copy-file    Copy files to development directory"
	@echo "  dev-create-dir   Create development directories"
	@echo "  check-local-registry  Check if local Docker registry is running"
	@echo "  build-airflow    Build Airflow Docker image"
	@echo "  install-airflow  Install/Upgrade Airflow Helm chart"
	@echo "  rmi-airflow      Remove Airflow Docker image"
	@echo "  uninstall-airflow Uninstall Airflow and remove PVCs"
	@echo "  build-api        Build Mediwatch API Docker image"
	@echo "  install-api      Install/Upgrade Mediwatch API Helm chart"
	@echo "  rmi-api          Remove Mediwatch API Docker image"
	@echo "  uninstall-api    Uninstall Mediwatch API and remove PVC"
	@echo "  build-ui         Build Mediwatch UI Docker image"
	@echo "  install-ui       Install/Upgrade Mediwatch UI Helm chart"
	@echo "  rmi-ui           Remove Mediwatch UI Docker image"
	@echo "  uninstall-ui     Uninstall Mediwatch UI"
	@echo "  jenkins-backup   Backup Jenkins credentials and configs"
	@echo "  jenkins-restore  Restore Jenkins credentials and configs"
	@echo "  jenkins-admin    Get Jenkins admin password"
	@echo "  help             Show this help message"