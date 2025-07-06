#!/usr/bin/env bash

set -e

ACTION=${1:-install}

cleanup() {
    echo "Starting cleanup..."

    echo "Deleting registry certificate and secret..."
    kubectl delete certificate registry-tls -n registry --ignore-not-found
    kubectl delete secret registry-tls -n registry --ignore-not-found

    echo "Deleting CertificateRequests in registry namespace..."
    for cr in $(kubectl get certificaterequest -n registry -o jsonpath='{.items[*].metadata.name}'); do
        kubectl delete certificaterequest $cr -n registry --ignore-not-found
    done

    echo "Deleting ClusterIssuer ca-issuer if exists..."
    kubectl delete clusterissuer ca-issuer --ignore-not-found

    echo "Deleting secret ca-key-pair in cert-manager namespace if exists..."
    kubectl delete secret ca-key-pair -n cert-manager --ignore-not-found

    echo "Deleting rootCA files..."
    rm -f rootCA.key rootCA.crt

    echo "Cleanup completed."
}

install() {
    echo "Installing cert-manager in Minikube..."
    helm repo add jetstack https://charts.jetstack.io
    helm repo update
    kubectl create namespace cert-manager || true

    helm install cert-manager jetstack/cert-manager \
        --namespace cert-manager \
        --version v1.18.2 \
        --set crds.enabled=true || echo "cert-manager may already be installed."

    echo "Waiting for cert-manager pods to be ready..."
    kubectl rollout status deployment cert-manager -n cert-manager
    kubectl rollout status deployment cert-manager-webhook -n cert-manager
    kubectl rollout status deployment cert-manager-cainjector -n cert-manager

    echo "Generating persistent Root CA..."
    openssl genrsa -out rootCA.key 4096
    openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 3650 \
        -out rootCA.crt \
        -subj "/CN=MyPersistentRootCA"

    echo "Creating Kubernetes secret for Root CA in cert-manager namespace..."
    kubectl create secret tls ca-key-pair \
        --cert=rootCA.crt \
        --key=rootCA.key \
        -n cert-manager

    echo "Creating ClusterIssuer..."
    kubectl apply -f config/certificate/issuer.yaml

    echo "Issuing TLS certificate for registry.local..."
    kubectl create namespace registry || true
    kubectl apply -f config/certificate/certificate.yaml

    echo "Waiting for the certificate to be issued..."
    for i in {1..30}; do
        STATUS=$(kubectl get certificate registry-tls -n registry -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')
        if [[ "$STATUS" == "True" ]]; then
            echo "Certificate is ready."
            break
        else
            echo "Waiting for certificate issuance... ($i/30)"
            sleep 5
        fi
    done

    echo "Trusting Root CA on local system..."
    sudo cp rootCA.crt /usr/local/share/ca-certificates/persistent-root-ca.crt
    sudo update-ca-certificates

    echo "Trusting Root CA for Docker..."
    sudo mkdir -p /etc/docker/certs.d/registry.local:443
    sudo cp rootCA.crt /etc/docker/certs.d/registry.local:443/ca.crt
    sudo systemctl restart docker

    echo "Injecting registry CA into Docker trust inside Minikube..."
    minikube ssh "sudo mkdir -p /etc/docker/certs.d/registry.local:443"
    minikube cp rootCA.crt /etc/docker/certs.d/registry.local:443/ca.crt
    echo "If using containerd:"
    minikube ssh "sudo systemctl restart containerd"

    echo "Setup complete. TLS is now configured for registry.local with a persistent Root CA."

}

case "$ACTION" in
    cleanup)
        cleanup
        ;;
    install)
        install
        ;;
    reinstall)
        cleanup
        install
        ;;
    *)
        echo "Usage: $0 {cleanup|install|reinstall}"
        exit 1
        ;;
esac
