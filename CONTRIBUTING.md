# Contributing to Mediwatch

## Overview

Thank you for your interest in contributing to Mediwatch! This guide will help you understand how to contribute to this MLOps project for patient readmission prediction.

## Development Environment Setup

### Prerequisites
- Ubuntu (required for bootstrap script)
- 4+ CPU cores, 16GB RAM, 30GB+ free disk space
- Git

### Initial Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/rakeshayola/mediwatch-2.git
   cd mediwatch-2
   ```

2. Run the bootstrap installer:
   ```bash
   chmod +x bootstrap_mk8s.sh
   ./bootstrap_mk8s.sh install
   ```

3. Set up Python environment:
   ```bash
   make psetup
   source .venv/bin/activate
   ```

## Project Structure

```
mediwatch-2/
├── api/                    # FastAPI backend service
├── airflow_dags/          # Airflow pipeline orchestration
├── ui/                    # Streamlit frontend application
├── config/                # Kubernetes and deployment configs
├── docs/                  # Documentation
├── notebooks/             # Jupyter notebooks for analysis
├── Makefile              # Build and deployment automation
├── bootstrap_mk8s.sh     # Infrastructure setup script
└── README.md             # Project overview
```

## Development Workflow

### 1. Creating a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Making Changes

#### Code Changes
- Follow existing code style and patterns
- Add comprehensive docstrings to new functions and classes
- Update configuration files if needed
- Test changes locally before committing

#### Documentation Changes
- Update relevant README files
- Add inline comments for complex logic
- Update API documentation if endpoints change
- Include usage examples where helpful

### 3. Testing Your Changes

#### API Testing
```bash
# Start the API locally
cd api
python app.py

# Test endpoints
curl http://localhost:5000/health
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d @test_data.json
```

#### Airflow DAG Testing
```bash
# Test individual scripts
python airflow_dags/scripts/download_data.py
python airflow_dags/scripts/evaluate_model.py

# Validate DAG syntax
python -c "import airflow_dags.data_pipeline"
```

#### UI Testing
```bash
cd ui
streamlit run streamit_ui.py
```

### 4. Committing Changes
```bash
git add .
git commit -m "feat: add new feature description"
```

Use conventional commit messages:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `refactor:` for code refactoring
- `test:` for adding tests

### 5. Submitting a Pull Request
1. Push your branch: `git push origin feature/your-feature-name`
2. Create a Pull Request on GitHub
3. Provide a clear description of changes
4. Link any related issues

## Code Style Guidelines

### Python Code
- Follow PEP 8 style guide
- Use meaningful variable and function names
- Add type hints where appropriate
- Include comprehensive docstrings

Example:
```python
def process_patient_data(data: pd.DataFrame, config: SimpleConfig) -> pd.DataFrame:
    """
    Process patient data for model training.
    
    Args:
        data: Raw patient data DataFrame
        config: Configuration object with processing parameters
        
    Returns:
        Processed DataFrame ready for model training
        
    Raises:
        ValueError: If required columns are missing
    """
    # Implementation here
    pass
```

### Configuration Files
- Use meaningful parameter names
- Add comments explaining purpose
- Follow YAML best practices
- Include validation where possible

### Documentation
- Write clear, concise documentation
- Include examples and usage scenarios
- Update README files when adding new components
- Use proper markdown formatting

## Component-Specific Guidelines

### API Development
- Add new endpoints following RESTful conventions
- Include input validation using Pydantic models
- Add comprehensive error handling
- Update API documentation in README

### Airflow DAGs
- Use descriptive task names
- Add proper error handling and retries
- Include logging for debugging
- Follow the existing DAG structure

### UI Development
- Maintain consistent user experience
- Add input validation and error messages
- Test with different data scenarios
- Ensure responsive design

### MLflow Integration
- Log all experiments with meaningful names
- Include proper model signatures
- Add model metadata and descriptions
- Use consistent naming conventions

## Infrastructure Changes

### Kubernetes Manifests
- Test changes in local MicroK8s cluster
- Validate YAML syntax
- Include resource limits and requests
- Add proper labels and annotations

### Helm Charts
- Follow Helm best practices
- Include configurable values
- Add chart documentation
- Test upgrades and rollbacks

## Debugging and Troubleshooting

### Common Issues
1. **Pod not starting**: Check logs with `kubectl logs <pod-name>`
2. **Service not accessible**: Verify ingress and service configurations
3. **MLflow connectivity**: Test URLs with `get_valid_mlflow_urls()`
4. **API errors**: Check FastAPI logs and model loading

### Debugging Tools
- `kubectl` for Kubernetes debugging
- Airflow UI for pipeline monitoring
- MLflow UI for experiment tracking
- Streamlit debug mode for UI issues

## Performance Considerations

### Resource Usage
- Monitor CPU and memory consumption
- Optimize Docker images for size
- Use appropriate resource limits
- Consider horizontal scaling needs

### Data Processing
- Optimize pandas operations
- Use efficient data formats
- Implement data validation
- Handle large datasets appropriately

## Security Guidelines

### Best Practices
- Never commit secrets or credentials
- Use environment variables for configuration
- Implement proper input validation
- Follow principle of least privilege

### Code Security
- Validate all user inputs
- Use parameterized queries
- Implement rate limiting where appropriate
- Regular dependency updates

## Quality Assurance

### Code Review Process
1. Self-review your changes before submitting PR
2. Ensure all documentation is updated
3. Test functionality manually
4. Address reviewer feedback promptly

### Testing Standards
- Test API endpoints with various inputs
- Validate DAG execution
- Check UI functionality across browsers
- Verify infrastructure deployments

## Community Guidelines

### Communication
- Be respectful and professional
- Provide constructive feedback
- Ask questions when uncertain
- Help others when possible

### Issue Reporting
- Use clear, descriptive titles
- Include reproduction steps
- Provide relevant logs and screenshots
- Tag issues appropriately

## Getting Help

### Resources
- Project README and documentation
- Inline code comments and docstrings
- Airflow and MLflow official documentation
- Kubernetes and Helm documentation

### Support Channels
- GitHub Issues for bug reports and feature requests
- Discussions for general questions
- Email for security-related concerns

## License

By contributing to Mediwatch, you agree that your contributions will be licensed under the same license as the project.

---

## Quick Reference

### Useful Commands
```bash
# Setup environment
make psetup && source .venv/bin/activate

# Deploy full stack
./bootstrap_mk8s.sh install

# Check status
kubectl get pods -A

# View logs
kubectl logs -f deployment/airflow-webserver -n airflow

# Access services
open http://airflow.local
open http://mlflow.local
```

### Key Files to Understand
- `README.md` - Project overview
- `docs/USER_GUIDE.md` - Detailed technical guide
- `airflow_dags/README.md` - Pipeline documentation
- `api/README.md` - API documentation
- `Makefile` - Build automation

Thank you for contributing to Mediwatch! 🏥✨