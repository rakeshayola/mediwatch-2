#!/bin/bash

# Copyright (c) 2025 Rakesh Ayolasomyajul
# Licensed under the MIT License.

set -e

MODE="$1"

START_TIME=$(date +%s)

log_time() {
    local END_TIME=$(date +%s)
    local TASK=$1
    local DURATION=$((END_TIME - START_TIME))
    echo "✅ [$TASK] completed in $DURATION seconds"
    START_TIME=$END_TIME
}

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

# -------------------------
# CLEANUP MODE
# -------------------------
if [ "$MODE" == "cleanup" ]; then
    echo "🧹 Cleaning up MicroK8s, Airflow, MLflow, Jenkins, Docker..."


    echo "Stopping and removing MicroK8s..."
    sudo microk8s stop || true
    sudo snap remove microk8s || true

    sudo rm -rf /var/mw
    sudo mv /etc/hosts_bk /etc/hosts 2>/dev/null || true

    echo "Removing Docker if installed..."
    sudo apt-get remove --purge -y docker-ce docker-ce-cli containerd.io docker.io || true
    sudo apt-get autoremove -y

    echo "✅ Cleanup complete."
    exit 0
fi

# -------------------------
# INSTALL MODE
# -------------------------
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
echo "Installing Docker..."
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

log_time "Docker installation"

# -----------------------------------
# MicroK8s
# -----------------------------------

echo "Installing MicroK8s..."
sudo snap install microk8s --classic --channel=1.29/stable

echo "Adding user to microk8s group..."
sudo usermod -aG microk8s $USER
sudo chown -f -R $USER ~/.kube || true

log_time "MicroK8s installation"

# -----------------------------------
# Configure MicroK8s containerd to use local registry via HTTP
# -----------------------------------
echo "Configuring MicroK8s containerd for insecure local registry..."

# Ensure /etc/hosts mapping
if ! grep -q "registry.local" /etc/hosts; then
    echo "127.0.0.1 registry.local" | sudo tee -a /etc/hosts
    echo "✅ Added registry.local to /etc/hosts"
fi


# 🎯 Group membership validation 
if groups | grep -qw microk8s && groups | grep -qw docker; then
  echo "✅ Current shell session recognizes 'microk8s' and 'docker' groups."
else
  echo ""
  echo "⚠️ You have been added to 'microk8s' and 'docker' groups, but this shell session hasn't picked up the changes."
  echo "   Please run:"
  echo "      newgrp microk8s"
  echo "      newgrp docker"
  echo "   —or log out and log back in (or reboot)—then re-run:"
  echo "      ./bootstrap_mk8s.sh install"
  echo ""
  exit 0
fi

# Proceed once groups are active
echo "Enabling MicroK8s add-ons: dns, storage, ingress, registry, metrics-server..."
sudo microk8s enable dns storage ingress registry metrics-server

# … (rest of your script: Helm install, Airflow, MLflow, Jenkins setup) …
log_time "MicroK8s add-ons enabled"

echo "Creating /var/mw structure..."
sudo mkdir -p /var/mw
sudo cp /etc/hosts /etc/hosts_bk

log_time "MicroK8s add-ons setup"

# -----------------------------------
# instal kubectl
# -----------------------------------
echo "Installing kubectl..."
echo "Setting up kubeconfig for Helm..."
mkdir -p ~/.kube
sudo microk8s kubectl config view --raw > ~/.kube/config
curl -LO "https://dl.k8s.io/release/$(curl -sL https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
sudo rm kubectl
log_time "kubectl installation"


# -----------------------------------
# Helm
# -----------------------------------
echo "Installing Helm..."
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
log_time "Helm installation"


# -----------------------------------
# Check if MicroK8s local registry on 32000 is up and ready
# -----------------------------------
kubectl apply -f config/registry/ingress.yaml || true
echo "🔄 Checking if MicroK8s registry is up on port 32000..."

# Wait for the registry pod to become ready
sudo microk8s kubectl wait --namespace container-registry --for=condition=Ready pod -l app=registry --timeout=300s

# Verify the registry is reachable via HTTP on port 32000
RETRIES=15
SLEEP_SECONDS=5
SUCCESS=false

for ((i=1;i<=RETRIES;i++)); do
    if curl -s http://registry.local:32000/v2/_catalog > /dev/null; then
        echo "✅ Local registry is reachable on http://registry.local:32000"
        SUCCESS=true
        break
    else
        echo "⏳ Waiting for registry to respond... Attempt $i/$RETRIES"
        sleep $SLEEP_SECONDS
    fi
done

if [ "$SUCCESS" = false ]; then
    echo "❌ ERROR: MicroK8s registry is not responding on http://registry.local:32000"
    echo "Please check registry pod logs:"
    echo "    sudo microk8s kubectl logs -n container-registry -l app=registry"
    exit 1
fi

echo "✅ MicroK8s registry is up and ready."


# -----------------------------------
# Airflow
# -----------------------------------

echo "Installing Apache Airflow via Helm..."
kubectl create namespace airflow || true
helm repo add apache-airflow https://airflow.apache.org
helm repo update

kubectl apply -f config/airflow/pv-airflow-dags.yaml
make copy-file
make all-airflow

echo "Waiting for Airflow webserver pod to be ready..."
kubectl wait --namespace airflow --for=condition=Ready pod --selector=component=webserver --timeout=600s
if ! grep -q "airflow.local" /etc/hosts; then
    echo "127.0.0.1 airflow.local" | sudo tee -a /etc/hosts
fi

log_time "Airflow installation"

# -----------------------------------
# MLflow
# -----------------------------------
echo "Installing MLflow via Helm..."
kubectl create namespace mlflow || true
kubectl apply -f config/mlflow/pv-mlflow.yaml 
helm install mlflow -n mlflow config/mlflow/
kubectl wait --namespace mlflow --for=condition=Ready pod --selector=app=mlflow --timeout=600s
if ! grep -q "mlflow.local" /etc/hosts; then
    echo "127.0.0.1 mlflow.local" | sudo tee -a /etc/hosts
fi

log_time "MLflow installation"

# -----------------------------------
# Jenkins
# -----------------------------------
echo "Installing Jenkins via Helm..."
helm repo add jenkins https://charts.jenkins.io
helm repo update
kubectl create namespace jenkins || true
sudo microk8s config > microk8s-kubeconfig
kubectl create secret generic microk8s-kubeconfig \
    --from-file=config=microk8s-kubeconfig \
    -n jenkins

helm install jenkins jenkins/jenkins -n jenkins -f config/jenkins/jenkins_settings.yaml
kubectl wait --namespace jenkins --for=condition=Ready pod --selector=app.kubernetes.io/component=jenkins-controller --timeout=600s
if ! grep -q "jenkins.local" /etc/hosts; then
    echo "127.0.0.1 jenkins.local" | sudo tee -a /etc/hosts
fi
kubectl apply -f config/jenkins/jenkins_service.yaml
sudo rm microk8s-kubeconfig
log_time "Jenkins installation"

# -----------------------------------
# Create a secret for the local registry
# -----------------------------------
echo "Creating Kubernetes secret for local registry..."
microk8s kubectl create secret generic regcred \
  --from-literal=.dockerconfigjson='{
    "auths": {
      "registry.container-registry.svc.cluster.local:5000": {
        "auth": "",
        "email": "none"
      }
    }
  }' \
  --type=kubernetes.io/dockerconfigjson \
  -n jenkins
log_time "Local registry secret creation"

echo ""
echo "✅ Installation complete!"
echo "🌐 Access your stack:"
echo "   - Airflow:  http://airflow.local/"
echo "   - MLflow:   http://mlflow.local/"
echo "   - Jenkins:  http://jenkins.local/"
echo ""
echo "✅ Testing cluster status..."
microk8s status --wait-ready
kubectl get nodes
kubectl get pods --all-namespaces
echo ""
echo "⚠️ If you cannot access services, ensure your /etc/hosts and DNS are correct."
echo "⚠️ If you see permission errors, ensure you reloaded groups: 'newgrp microk8s' and 'newgrp docker'."
