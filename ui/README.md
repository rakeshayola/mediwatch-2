# Mediwatch UI - Streamlit Application

## Overview

The Mediwatch UI is a Streamlit-based web application that provides an interactive interface for patient readmission prediction and data drift analysis. It serves as the frontend for the Mediwatch MLOps pipeline, allowing healthcare professionals to make predictions and monitor model performance.

## Features

### 🔮 Patient Readmission Prediction
- Interactive form for entering patient details
- Real-time prediction using the Mediwatch API
- Detailed prediction results with confidence levels
- Historical data saving for model retraining

### 📊 Data Drift Analysis
- Comparison of current patient data with historical records
- Interactive drift visualization using Evidently AI
- Downloadable drift reports
- Color-coded drift metrics

## Architecture

```
ui/
└── streamit_ui.py    # Main Streamlit application
```

## Application Structure

### Main Tabs

#### 1. Predict Tab
- **Patient Information Form**: Collects comprehensive patient details
- **Prediction Display**: Shows readmission risk assessment
- **Data Saving**: Stores input for future model training

#### 2. Insights Tab
- **Drift Analysis**: Compares latest input with historical data
- **Interactive Charts**: Visualizes feature drift scores
- **Report Export**: Downloads drift analysis as CSV

### Sidebar
- **Prediction Results**: Real-time display of prediction outcomes
- **Save to Training**: Option to save current input for model retraining

## Patient Data Fields

### Demographics
- Race (African American, Asian, Caucasian, Hispanic, Other)
- Gender (Male, Female)
- Age groups (10-year ranges from 0-100)

### Medical History
- Time in hospital
- Number of outpatient visits
- Number of emergency visits
- Number of inpatient visits

### Diagnosis Information
- Primary diagnosis categories:
  - Circulatory system diseases
  - Respiratory system diseases
  - Digestive system diseases
  - Diabetes mellitus
  - Injury and poisoning
  - Musculoskeletal diseases
  - Genitourinary diseases
  - Neoplasms
  - Other conditions

### Treatment Details
- Medication changes (Yes/No)
- Diabetes medication (Yes/No)

## API Integration

### Endpoints Used
- `POST /predict`: Get readmission predictions
- `GET /historic_data`: Retrieve historical patient data
- `POST /save_form`: Save current patient data

### Base API URL
```python
BASE_API_URL = "http://mediwatchapi.mediwatch.svc.cluster.local"
```

## Data Drift Analysis

### Technology
- **Evidently AI**: Data drift detection framework
- **DataDriftPreset**: Comprehensive drift analysis suite

### Features
- Statistical drift detection for numerical features
- Categorical drift analysis
- Interactive visualizations with Plotly
- Threshold-based alerts

### Drift Visualization
- Color-coded bar charts (Green: No drift, Red: Drift detected)
- Sortable data tables
- Feature-level drift scores
- Export capabilities

## User Interface Components

### Input Widgets
- **Sliders**: Numerical inputs (hospital stay, visits)
- **Radio Buttons**: Categorical selections (race, gender, age)
- **Checkboxes**: Boolean selections (medication status)

### Output Components
- **Metrics**: Prediction confidence and risk assessment
- **Charts**: Interactive Plotly visualizations
- **Tables**: Sortable data grids
- **Download Buttons**: CSV export functionality

## Styling and UX

### Visual Design
- Clean, medical-themed interface
- Intuitive navigation with tabs
- Responsive layout
- Color-coded results for quick interpretation

### User Experience
- Progressive disclosure of information
- Real-time feedback
- Error handling and validation
- Success/error notifications

## Dependencies

```python
streamlit          # Web application framework
requests          # API communication
pandas           # Data manipulation
evidently        # Data drift detection
plotly           # Interactive visualizations
json             # Data serialization
```

## Configuration

### Environment Setup
```bash
pip install streamlit requests pandas evidently plotly
```

### API Configuration
Update the `BASE_API_URL` variable to match your API deployment:
```python
BASE_API_URL = "http://your-api-endpoint"
```

## Running the Application

### Local Development
```bash
streamlit run streamit_ui.py
```

### Docker Deployment
```bash
docker run -p 8501:8501 -v $(pwd):/app mediwatch-ui
```

### Kubernetes Deployment
```bash
kubectl apply -f ui-deployment.yaml
```

## Usage Workflow

### Making Predictions
1. Navigate to the "Predict" tab
2. Fill in patient information form
3. Click "Predict" to get readmission risk
4. Review results in sidebar
5. Optionally save data for training

### Analyzing Data Drift
1. Switch to "Insights" tab
2. Click "Run Drift Analysis"
3. Review drift table and charts
4. Download drift report if needed

## Prediction Output

### Risk Categories
- **No readmission**: Low risk patient
- **<30 days readmission**: High risk, may need immediate intervention
- **>30 days readmission**: Moderate risk, underlying conditions

### Confidence Levels
- Numerical prediction values
- Interpretable risk summaries
- Clinical decision support information

## Data Privacy

- No sensitive data stored locally
- API communication over secure channels
- Historical data managed by backend systems
- Compliance with healthcare data regulations

## Monitoring and Logging

- Streamlit built-in logging
- API response monitoring
- Error tracking and reporting
- Performance metrics

## Customization

### Theming
Modify CSS styling in the Streamlit configuration:
```python
st.set_page_config(
    page_title="Mediwatch",
    page_icon="🏥",
    layout="wide"
)
```

### Feature Addition
- Add new input fields to the form
- Extend drift analysis capabilities
- Integrate additional visualization options
- Enhance prediction explanability

## Troubleshooting

### Common Issues
- **API Connection**: Verify API endpoint accessibility
- **Data Loading**: Check historical data availability
- **Drift Analysis**: Ensure sufficient historical data
- **Performance**: Monitor memory usage for large datasets

### Debug Mode
Enable Streamlit debug mode for development:
```bash
streamlit run streamit_ui.py --logger.level=debug
```

## Future Enhancements

- Real-time model performance monitoring
- Advanced analytics dashboards
- Multi-user authentication
- Integration with electronic health records
- Mobile-responsive design improvements

## Author

Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.