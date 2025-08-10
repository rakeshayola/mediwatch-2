# Documentation Index

Welcome to the Mediwatch documentation! This index will help you find the information you need quickly.

## 📚 Documentation Overview

Mediwatch is an MLOps-driven pipeline for patient readmission prediction. The documentation is organized by component and use case to help you find relevant information efficiently.

## 🚀 Getting Started

| Document | Description | Audience |
|----------|-------------|----------|
| [README.md](README.md) | Project overview, setup instructions, and API reference | All users |
| [USER_GUIDE.md](docs/USER_GUIDE.md) | Complete developer guide with technical details | Developers, DevOps |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute to the project | Contributors |

## 🏗️ Architecture & Components

### Core Components
| Component | Documentation | Description |
|-----------|---------------|-------------|
| **API** | [api/README.md](api/README.md) | FastAPI service for model serving and predictions |
| **Airflow DAGs** | [airflow_dags/README.md](airflow_dags/README.md) | Data pipeline orchestration and model training |
| **UI** | [ui/README.md](ui/README.md) | Streamlit web interface for predictions and monitoring |
| **Configuration** | [config/README.md](config/README.md) | Kubernetes deployment and infrastructure setup |

### System Architecture
```mermaid
graph LR
    UI[Streamlit UI] --> API[FastAPI Service]
    API --> MLflow[MLflow Registry]
    Airflow[Airflow DAGs] --> MLflow
    Airflow --> Data[Data Storage]
    API --> Data
    Jenkins[Jenkins CI/CD] --> API
    Jenkins --> UI
```

## 📖 Documentation by Use Case

### For Users
- **Getting Started**: [README.md](README.md) → [USER_GUIDE.md](docs/USER_GUIDE.md)
- **Making Predictions**: [ui/README.md](ui/README.md)
- **API Integration**: [api/README.md](api/README.md)

### For Developers
- **Development Setup**: [CONTRIBUTING.md](CONTRIBUTING.md)
- **Pipeline Development**: [airflow_dags/README.md](airflow_dags/README.md)
- **API Development**: [api/README.md](api/README.md)
- **UI Development**: [ui/README.md](ui/README.md)

### For DevOps/SRE
- **Infrastructure Setup**: [config/README.md](config/README.md)
- **Deployment Guide**: [USER_GUIDE.md](docs/USER_GUIDE.md)
- **Troubleshooting**: [config/README.md](config/README.md#troubleshooting)

### For Data Scientists
- **Model Training**: [airflow_dags/README.md](airflow_dags/README.md#model-scripts)
- **Experiment Tracking**: [USER_GUIDE.md](docs/USER_GUIDE.md#model-lifecycle-with-mlflow)
- **Data Processing**: [airflow_dags/README.md](airflow_dags/README.md#data-processing-scripts)

## 🔧 Technical Reference

### API Documentation
- **Endpoints**: [README.md](README.md#model-prediction-api--endpoint-documentation)
- **Usage Examples**: [api/README.md](api/README.md#usage-example)
- **Model Schema**: [api/README.md](api/README.md#model-input-schema)

### Pipeline Documentation
- **DAG Architecture**: [airflow_dags/README.md](airflow_dags/README.md#dags)
- **Script Reference**: [airflow_dags/README.md](airflow_dags/README.md#scripts)
- **Configuration**: [airflow_dags/README.md](airflow_dags/README.md#configuration)

### Infrastructure Documentation
- **Kubernetes Setup**: [config/README.md](config/README.md#deployment-architecture)
- **Service Endpoints**: [config/README.md](config/README.md#service-endpoints)
- **Resource Management**: [config/README.md](config/README.md#resource-management)

## 📁 Code Documentation

### Python Modules
All Python files contain comprehensive docstrings following Google/NumPy conventions:

#### Airflow Components
- `airflow_dags/common/config_loader.py` - Configuration management
- `airflow_dags/common/utils.py` - Logging and utility functions
- `airflow_dags/scripts/` - Data processing and model scripts
- `airflow_dags/*.py` - DAG definitions

#### API Components
- `api/app.py` - FastAPI application with endpoints

#### UI Components
- `ui/streamit_ui.py` - Streamlit web application

### Configuration Files
- `airflow_dags/config/config.prd.yaml` - Pipeline configuration
- `api/config/values.yaml` - API deployment configuration
- `config/airflow/requirements.txt` - Python dependencies

## 🎯 Quick Navigation

### By Task
| I want to... | Go to... |
|--------------|----------|
| **Set up the project** | [README.md](README.md#setup-instructions) |
| **Deploy to Kubernetes** | [USER_GUIDE.md](docs/USER_GUIDE.md#bootstrap--installation) |
| **Make a prediction** | [api/README.md](api/README.md#usage-example) |
| **Customize the UI** | [ui/README.md](ui/README.md#customization) |
| **Add a new DAG** | [airflow_dags/README.md](airflow_dags/README.md) |
| **Troubleshoot issues** | [config/README.md](config/README.md#troubleshooting) |
| **Contribute code** | [CONTRIBUTING.md](CONTRIBUTING.md) |

### By Skill Level
| Level | Start Here | Then Read |
|-------|------------|-----------|
| **Beginner** | [README.md](README.md) | [ui/README.md](ui/README.md) |
| **Intermediate** | [USER_GUIDE.md](docs/USER_GUIDE.md) | [api/README.md](api/README.md) |
| **Advanced** | [airflow_dags/README.md](airflow_dags/README.md) | [config/README.md](config/README.md) |

## 🏷️ Documentation Tags

### By Technology
- **MLflow**: [README.md](README.md), [airflow_dags/README.md](airflow_dags/README.md), [api/README.md](api/README.md)
- **Airflow**: [airflow_dags/README.md](airflow_dags/README.md), [USER_GUIDE.md](docs/USER_GUIDE.md)
- **Kubernetes**: [config/README.md](config/README.md), [USER_GUIDE.md](docs/USER_GUIDE.md)
- **FastAPI**: [api/README.md](api/README.md), [README.md](README.md)
- **Streamlit**: [ui/README.md](ui/README.md)

### By Topic
- **Installation**: [README.md](README.md), [USER_GUIDE.md](docs/USER_GUIDE.md), [CONTRIBUTING.md](CONTRIBUTING.md)
- **Configuration**: [config/README.md](config/README.md), [airflow_dags/README.md](airflow_dags/README.md)
- **API Usage**: [api/README.md](api/README.md), [README.md](README.md)
- **Troubleshooting**: [config/README.md](config/README.md), [USER_GUIDE.md](docs/USER_GUIDE.md)

## 📊 Documentation Statistics

- **Total Documents**: 7 main documents + inline code documentation
- **Coverage**: All major components documented
- **Code Documentation**: 100% of Python files have comprehensive docstrings
- **Examples**: Extensive usage examples throughout
- **Architecture Diagrams**: Multiple diagrams showing system design

## 🔄 Keeping Documentation Updated

### For Contributors
- Update relevant README files when adding features
- Add docstrings to all new functions and classes
- Include usage examples for new APIs
- Update this index when adding new documentation

### For Maintainers
- Review documentation in PRs
- Ensure consistency across documents
- Update version-specific information
- Archive outdated information

## 📞 Documentation Support

If you can't find what you're looking for:

1. **Search the codebase**: Most functions have detailed docstrings
2. **Check GitHub Issues**: Look for similar questions
3. **Create an Issue**: Use the documentation label
4. **Contribute**: Help improve the documentation

---

**Last Updated**: January 2025  
**Maintained By**: Rakesh Ayolasomyajula  
**License**: MIT License

Thank you for using Mediwatch! 🏥✨