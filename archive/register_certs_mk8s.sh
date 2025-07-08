#!/usr/bin/env bash

set -e

ACTION=${1:-install}

MK="microk8s kubectl"

cleanup() {
    echo "Starting cleanup..."

    echo "Deleting registry certificate and secret..."
    $MK delete certificate registry-tls -n registry --ignore-not-found
    $MK delete secret registry-tls -n registry --ignore-not-found

    echo "Deleting CertificateRequests in registry namespace..."
    for cr in $($MK get certificaterequest -n registry -o jsonpath='{.items[*].metadata.name}'); do
        $MK delete certificaterequest $cr -n registry --ignore-not-found
    done

    echo "Deleting ClusterIssuer ca-issuer if exists..."
    $MK delete clusterissuer ca-issuer --ignore-not-found

    echo "Deleting secret ca-key-pair in cert-manager namespace if exists..."
    $MK delete secret ca-key-pair -n cert-manager --ignore-not-found

    echo "Deleting rootCA files..."
    rm -f rootCA.key rootCA.crt

    echo "Cleanup completed."
}

install() {
    echo "Enabling cert-manager in MicroK8s..."
    microk8s enable cert-manager

    echo "Waiting for cert-manager pods to be ready..."
    $MK rollout status deployment cert-manager -n cert-manager
    $MK rollout status deployment cert-manager-webhook -n cert-manager
    $MK rollout status deployment cert-manager-cainjector -n cert-manager

    echo "Generating persistent Root CA..."
    openssl genrsa -out rootCA.key 4096
    openssl req -x509 -new -nodes -key rootCA.key -sha256 -days 3650 \
        -out rootCA.crt \
        -subj "/CN=MyPersistentRootCA"

    echo "Creating Kubernetes secret for Root CA in cert-manager namespace..."
    $MK create secret tls ca-key-pair \
        --cert=rootCA.crt \
        --key=rootCA.key \
        -n cert-manager

    echo "Creating ClusterIssuer..."
    $MK apply -f config/certificate/issuer.yaml

    echo "Issuing TLS certificate for registry.local..."
    $MK create namespace registry || true
    $MK apply -f config/certificate/certificate.yaml

    echo "Waiting for the certificate to be issued..."
    for i in {1..30}; do
        STATUS=$($MK get certificate registry-tls -n registry -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')
        if [[ "$STATUS" == "True" ]]; then
            echo "✅ Certificate is ready."
            break
        else
            echo "⏳ Waiting for certificate issuance... ($i/30)"
            sleep 5
        fi
    done

    echo "Trusting Root CA on local system..."
    sudo cp rootCA.crt /usr/local/share/ca-certificates/persistent-root-ca.crt
    sudo update-ca-certificates

    echo "Trusting Root CA for Docker (if pushing to TLS registry)..."
    sudo mkdir -p /etc/docker/certs.d/registry.local:443
    sudo cp rootCA.crt /etc/docker/certs.d/registry.local:443/ca.crt
    sudo systemctl restart docker

    echo "Injecting Root CA into MicroK8s containerd trust store..."
    sudo cp rootCA.crt /var/snap/microk8s/current/certs/ca.crt
    sudo microk8s stop
    sudo microk8s start
    echo "✅ Root CA trusted by MicroK8s containerd."

    echo "✅ Setup complete. TLS is now configured with a persistent Root CA for MicroK8s workloads and ingress."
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
