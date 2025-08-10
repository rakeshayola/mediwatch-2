# Mediwatch Configuration

## Overview

This directory contains configuration files and Kubernetes manifests for deploying the Mediwatch MLOps platform. It includes Helm charts, persistent volume configurations, and service definitions for the complete infrastructure stack.

## Directory Structure

```
config/
├── airflow/           # Airflow-specific configurations
│   └── requirements.txt   # Python dependencies for Airflow
├── jenkins/           # Jenkins CI/CD configurations
├── mlflow/           # MLflow tracking server setup
│   └── templates/
│       └── NOTES.txt     # Deployment notes and instructions
└── registry/         # Container registry configurations
```

## Components

### Airflow Configuration

#### `airflow/requirements.txt`
Python dependencies required for Airflow DAGs and scripts:

```txt
mlflow
scikit-learn
xgboost
pandas
category-encoders
evidently
requests
pyyaml
```

**Purpose**: Ensures all Airflow workers have necessary libraries for:
- MLflow integration
- Machine learning model training
- Data processing and encoding
- Data drift detection
- API communication

### MLflow Configuration

#### `mlflow/templates/NOTES.txt`
Post-deployment instructions and access information for MLflow tracking server.

**Contents**:
- Service access URLs
- Configuration validation steps
- Troubleshooting guidance

### Jenkins Configuration

CI/CD pipeline configurations for:
- API image building and deployment
- UI application deployment
- Model pipeline orchestration
- Automated testing and validation

### Registry Configuration

Container registry setup for:
- Local MicroK8s registry at `registry.local:32000`
- Image storage and distribution
- Security and access control

## Deployment Architecture

### Infrastructure Components

1. **MicroK8s Cluster**
   - Local Kubernetes development environment
   - Built-in container registry
   - Ingress controller for external access

2. **Persistent Storage**
   - MLflow artifacts storage
   - Airflow DAGs and data persistence
   - Jenkins configuration and build artifacts

3. **Networking**
   - Ingress routes for web interfaces
   - Service discovery within cluster
   - External load balancing

### Service Endpoints

- **Airflow**: `http://airflow.local/`
- **MLflow**: `http://mlflow.local/`
- **Jenkins**: `http://jenkins.local/`
- **API**: `http://mediwatchapi.local/`
- **UI**: `http://mediwatchui.local/`
- **Registry**: `http://registry.local:32000/`

## Helm Charts

### API Service Chart
Located in `../api/config/`:
- Deployment configuration
- Service and ingress setup
- Environment variable management
- Resource limits and requests

### Values Configuration
```yaml
replicaCount: 1
image:
  repository: localhost:32000/mediwatch-rest-api
  tag: latest
  pullPolicy: IfNotPresent

env:
  MODEL_NAME: BestClassifier
  MODEL_VERSION: 1

service:
  type: NodePort
  port: 80
  targetPort: 5000

resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 250m
    memory: 1Gi
```

## Configuration Management

### Environment-Based Configuration
- **Development**: Local MicroK8s setup
- **Production**: Configuration parameters in YAML files
- **Environment Variables**: Runtime configuration via Kubernetes

### Configuration Loading
The application uses a centralized configuration loader:
```python
from common.config_loader import ConfigLoader
loader = ConfigLoader()
config = loader.get()
```

### Configuration Files
- `airflow_dags/config/config.prd.yaml`: Airflow pipeline configuration
- `api/config/values.yaml`: API deployment configuration
- Various Kubernetes manifests for infrastructure

## Security Considerations

### Network Security
- Internal cluster communication over service mesh
- Ingress-controlled external access
- TLS termination at ingress layer

### Secrets Management
- Kubernetes secrets for sensitive data
- Environment variable injection
- MLflow authentication (when enabled)

### Access Control
- Role-based access control (RBAC)
- Service account management
- Network policies for traffic isolation

## Resource Management

### Compute Resources
```yaml
resources:
  limits:
    cpu: 500m
    memory: 2Gi
  requests:
    cpu: 250m
    memory: 1Gi
```

### Storage Resources
- Persistent volumes for data persistence
- Shared storage between services
- Backup and recovery strategies

## Monitoring and Logging

### Observability Stack
- Kubernetes metrics-server
- Application-level logging
- MLflow experiment tracking
- Airflow task monitoring

### Health Checks
- Kubernetes liveness and readiness probes
- Application health endpoints
- Service dependency monitoring

## Deployment Process

### Bootstrap Installation
```bash
./bootstrap_mk8s.sh install
```

### Manual Deployment
```bash
# Install Airflow
helm repo add apache-airflow https://airflow.apache.org
helm install airflow apache-airflow/airflow

# Install MLflow
helm install mlflow ./mlflow

# Install API
helm install mediwatchapi ./api/config

# Install Jenkins
helm install jenkins ./jenkins
```

### Configuration Verification
```bash
kubectl get pods -A
kubectl get services
kubectl get ingress
```

## Troubleshooting

### Common Issues

#### Service Not Accessible
```bash
# Check service status
kubectl get svc -A
kubectl describe svc <service-name>

# Check ingress configuration
kubectl get ingress -A
kubectl describe ingress <ingress-name>
```

#### Pod Not Starting
```bash
# Check pod status
kubectl get pods -A
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

#### Storage Issues
```bash
# Check persistent volumes
kubectl get pv
kubectl get pvc -A
kubectl describe pv <volume-name>
```

### Configuration Validation

#### MLflow Connectivity
```python
from common.utils import get_valid_mlflow_urls
print(get_valid_mlflow_urls())
```

#### API Health Check
```bash
curl http://mediwatchapi.local/health
```

#### Registry Access
```bash
curl http://registry.local:32000/v2/_catalog
```

## Maintenance

### Updates and Upgrades
```bash
# Update Helm charts
helm repo update
helm upgrade airflow apache-airflow/airflow
helm upgrade mediwatchapi ./api/config

# Update container images
docker build -t registry.local:32000/mediwatch-rest-api:latest ./api
docker push registry.local:32000/mediwatch-rest-api:latest
```

### Backup Procedures
- Export Kubernetes configurations
- Backup persistent volume data
- Export MLflow experiments and models
- Save Airflow DAG history

### Cleanup
```bash
./bootstrap_mk8s.sh cleanup
```

## Best Practices

### Configuration Management
- Use environment-specific configuration files
- Implement configuration validation
- Version control all configuration changes
- Document configuration parameters

### Security
- Regular security updates
- Principle of least privilege
- Network segmentation
- Audit logging

### Performance
- Resource monitoring and optimization
- Horizontal pod autoscaling
- Load balancing configuration
- Storage optimization

## Author

Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.