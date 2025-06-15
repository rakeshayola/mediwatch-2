import streamlit as st
import requests
import json

API_URL = "http://mlflow-api.local/predict"  # This should match the service exposed in your cluster

st.title("MLflow Model Prediction")

# Example form input fields
form = st.form(key="predict_form")
time_in_hospital = form.number_input("Time in Hospital", min_value=0)
number_outpatient = form.number_input("Number of Outpatient Visits", min_value=0)
number_emergency = form.number_input("Number of Emergency Visits", min_value=0)
number_inpatient = form.number_input("Number of Inpatient Visits", min_value=0)
diag_group = form.text_input("Diagnosis Group", "Circulatory")
diag_value = form.number_input("Diagnosis Code", min_value=0)

# Dummy booleans for categorical variables (you would want to generate these properly)
race_caucasian = form.checkbox("Race: Caucasian", value=True)
gender_female = form.checkbox("Gender: Female", value=True)
age_40_50 = form.checkbox("Age: 40-50", value=True)
change_ch = form.checkbox("Change: Ch", value=True)
diabetesmed_yes = form.checkbox("Diabetes Med: Yes", value=True)

submit = form.form_submit_button("Predict")

if submit:
    features = {
        "time_in_hospital": time_in_hospital,
        "number_outpatient": number_outpatient,
        "number_emergency": number_emergency,
        "number_inpatient": number_inpatient,
        "diag_group": diag_group,
        "diag_value": diag_value,
        "race_AfricanAmerican": False,
        "race_Asian": False,
        "race_Caucasian": race_caucasian,
        "race_Hispanic": False,
        "race_Other": False,
        "gender_Female": gender_female,
        "gender_Male": not gender_female,
        "age_[0-10)": False,
        "age_[10-20)": False,
        "age_[20-30)": False,
        "age_[30-40)": False,
        "age_[40-50)": age_40_50,
        "age_[50-60)": False,
        "age_[60-70)": False,
        "age_[70-80)": False,
        "age_[80-90)": False,
        "age_[90-100)": False,
        "change_Ch": change_ch,
        "change_No": not change_ch,
        "diabetesMed_No": not diabetesmed_yes,
        "diabetesMed_Yes": diabetesmed_yes
    }

    try:
        response = requests.post(API_URL, json={"features": features})
        response.raise_for_status()
        prediction = response.json()["prediction"]
        st.success(f"Predicted Class: {prediction}")
    except Exception as e:
        st.error(f"API call failed: {e}")
