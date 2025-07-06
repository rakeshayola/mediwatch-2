# Copyright (c) 2025 Rakesh Ayolasomyajul
# This project is licensed under the MIT License - see the LICENSE file for details.

#!/bin/bash

set -e

MODE="$1"

#---------------------
# Helpers
#---------------------
START_TIME=$(date +%s)

log_time() {
    local END_TIME=$(date +%s)
    local TASK=$1
    local DURATION=$((END_TIME - START_TIME))
    echo "✅ [$TASK] completed in $DURATION seconds"
    START_TIME=$END_TIME
}



# ----------------------
# OS Compatibility Check
# ----------------------
echo "Checking OS compatibility..."
if [ -f /etc/os-release ]; then
    . /etc/os-release
    if [ "$ID" != "ubuntu" ]; then
        echo "❌ This script is designed for Ubuntu only. Detected OS: $ID"
        exit 1
    fi
else
    echo "❌ Unable to detect operating system. Aborting."
    exit 1
fi

# ----------------------
# CLEANUP MODE
# ----------------------
if [ "$MODE" == "cleanup" ]; then
    echo "🧹 Cleaning up Minikube, Airflow, MLflow, Docker..."

    # echo "Uninstalling Airflow namespace..."
    helm uninstall airflow -n airflow  --ignore-not-found 
    helm uninstall mlflow -n mlflow  --ignore-not-found 
    helm uninstall jenkins -n jenkins  --ignore-not-found 

    echo "Stopping Minikube..."
    minikube stop || true
    minikube delete || true
    sudo rm -rf /var/mw
    sudo mv /etc/hosts_bk /etc/hosts  2>/dev/null

    echo "Uninstalling Docker, Helm, kubectl, MLflow..."
    sudo apt-get remove --purge -y docker-ce docker-ce-cli containerd.io docker.io
    sudo apt-get remove --purge -y kubectl
    sudo apt-get remove --purge -y helm
    sudo apt-get autoremove -y
    sudo rm -f /usr/local/bin/minikube /usr/local/bin/kubectl /usr/local/bin/helm

    echo "✅ Cleanup complete."
    exit 0
fi

# ----------------------
# INSTALL MODE
# ----------------------
if [ "$MODE" != "install" ]; then
    echo "❌ Usage: $0 [install|cleanup]"
    exit 1
fi

echo "✅ Ubuntu detected. Proceeding with installation..."

echo "Updating system packages..."
sudo apt-get update -y && sudo apt-get upgrade -y

echo "Installing core dependencies..."
sudo apt-get install -y curl apt-transport-https ca-certificates gnupg lsb-release software-properties-common make

# Docker
echo "Installing Docker (Docker CE)..."
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] \
  https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER
sg docker -c "docker ps"

# kubectl
echo "Installing kubectl..."
curl -LO "https://dl.k8s.io/release/$(curl -sL https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
sudo rm kubectl

# Minikube
echo "Installing Minikube..."
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
sudo rm minikube-linux-amd64

echo "Starting Minikube with 8GB memory and 4 CPUs..."
sudo mkdir -p /var/mw
sudo cp /etc/hosts /etc/hosts_bk
minikube start --driver=docker --memory=8192 --cpus=4 --mount --mount-string "/var/mw:/var/mw" --force --insecure-registry="registry.local" 

echo "Enabling ingress..."
minikube addons enable ingress

echo "Enabling metrics-server..."
minikube addons enable metrics-server

echo "Install k9s..."
curl -sS https://webi.sh/k9s | bash
source ~/.config/envman/PATH.env

# Helm
echo "Installing Helm..."
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# install local registry
kubectl apply -f config/registry/docker-registry.yaml
# Wait for the registry pod to be ready
echo "Waiting for local registry pod to be ready..."
kubectl wait --namespace registry --for=condition=Ready pod --selector=app=registry --timeout=600s

# Add local registry to Docker daemon
echo "Configuring Docker to use local registry..."
cat <<EOF | sudo tee /etc/docker/daemon.json
{
  "insecure-registries" : ["localhost:5000"]
}
EOF

#install cert manager
echo "Installing Cert Manager..."
helm repo add jetstack https://charts.jetstack.io
helm repo update
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager --create-namespace \
  --version v1.18.2 \
  --set installCRDs=true

# Airflow
echo "Installing Apache Airflow via Helm..."
kubectl create namespace airflow || true
helm repo add apache-airflow https://airflow.apache.org
helm repo update
kubectl apply -f config/airflow/pv-airflow-dags.yaml
#make dir sructure
make copy-file
#build and install airflow image 
make all-airflow
echo "Waiting for Airflow webserver pod to be ready..."
kubectl wait --namespace airflow --for=condition=Ready pod --selector=component=webserver --timeout=600s
echo "$(minikube ip) airflow.local" | sudo tee -a /etc/hosts

# MLflow
echo "Installing ML flow via Helm..."
sudo mkdir -p /var/mw/mlartifacts
sudo chmod 777 mlartifacts
kubectl create namespace mlflow || true
kubectl apply -f config/mlflow/pv-airflow.yaml
helm install mlflow -n mlflow config/mlflow/
kubectl wait --namespace mlflow --for=condition=Ready pod --selector=app=mlflow  --timeout=600s
echo "$(minikube ip) mlflow.local" | sudo tee -a /etc/hosts

#Jenkins 
echo "Installing Jenkins Helm..."
helm repo add jenkins https://charts.jenkins.io
helm repo update
kubectl create namespace jenkins || true
helm install jenkins jenkins/jenkins -n jenkins -f  config/jenkins/jenkins_settings.yaml
kubectl wait --namespace jenkins --for=condition=Ready pod --selector=component=jenkins-controller   --timeout=600s
echo "$(minikube ip) jenkins.local" | sudo tee -a /etc/hosts

echo "✅ Installation complete!"
echo "🌐 Airflow: http://airflow.local/"
echo "🌐 mlflow: http://mlflow.local)/"
echo "🌐 mlflow: http://team.local)/"

