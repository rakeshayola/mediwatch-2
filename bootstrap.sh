# Copyright (c) 2025 Rakesh Ayolasomyajul
# This project is licensed under the MIT License - see the LICENSE file for details.

#!/bin/bash

set -e

MODE="$1"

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
    # kubectl delete namespace airflow --ignore-not-found

    # echo "Removing MLflow script..."
    # rm -f ~/mlflow_start.sh

    echo "Stopping Minikube..."
    minikube stop || true
    minikube delete || true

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
sudo apt-get install -y curl apt-transport-https ca-certificates gnupg lsb-release software-properties-common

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
minikube start --driver=docker --memory=8192 --cpus=4 --force

echo "Enabling ingress..."
minikube addons enable ingress

# Helm
echo "Installing Helm..."
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Airflow
echo "Installing Apache Airflow via Helm..."
kubectl create namespace airflow || true
helm repo add apache-airflow https://airflow.apache.org
helm repo update

helm upgrade --install airflow apache-airflow/airflow \
  --namespace airflow \
  --set executor=LocalExecutor \
  --set airflow.image.tag=2.9.0 \
  --set web.resources.requests.cpu=4000m \
  --set web.resources.requests.memory=4Gi \
  --set scheduler.resources.requests.cpu=4000m \
  --set scheduler.resources.requests.memory=4Gi \
  --set workers.resources.requests.cpu=4000m \
  --set workers.resources.requests.memory=4Gi \
  --set createUser=true \
  --set defaultUser.username=admin \
  --set defaultUser.password=admin

echo "Waiting for Airflow webserver pod to be ready..."
kubectl wait --namespace airflow --for=condition=Ready pod --selector=app.kubernetes.io/component=webserver --timeout=600s

# MLflow
echo "Installing MLflow using pip..."
sudo apt-get install -y python3-pip
pip3 install mlflow

cat <<EOF > ~/mlflow_start.sh
#!/bin/bash
mlflow ui --host 0.0.0.0 --port 5000
EOF
chmod +x ~/mlflow_start.sh

echo "✅ Installation complete!"
echo "ℹ️  Log out and log back in for Docker group changes to apply."
echo "🌐 Airflow: http://$(minikube ip)/ (Ingress not yet configured)"
echo "🚀 To start MLflow UI: ~/mlflow_start.sh"
