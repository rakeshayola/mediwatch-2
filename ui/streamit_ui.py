#copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""
Mediwatch Patient Readmission Prediction UI
This Streamlit application provides an interactive interface for predicting patient readmission risk and analyzing data drift in hospital records. It integrates with backend APIs for prediction, historical data retrieval, and saving user inputs for training.
Main Features:
---------------
- Patient Readmission Prediction:
    - Collects patient details (hospital stay, visits, diagnosis, race, gender, age, medication status).
    - Sends input data to a prediction API and displays the predicted class, summary, and confidence.
    - Allows saving input data and prediction to the server for future model training.
- Data Drift Analysis:
    - Compares the latest patient input with historical data using Evidently's DataDriftPreset.
    - Displays a sortable drift table and a color-coded bar chart of feature drift scores.
    - Provides an option to download the drift report as CSV.
Tabs:
-----
- "Predict": Input patient details and view prediction results.
- "Insights": Run data drift analysis and visualize drift metrics.
Sidebar:
--------
- Displays prediction results and allows saving input data for training.
API Endpoints:
--------------
- Prediction: POST /predict
- Historical Data: GET /historic_data
- Save Input: POST /save_form
Dependencies:
-------------
- streamlit
- requests
- pandas
- evidently
- plotly
Author:
-------
- Copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
"""


import streamlit as st
import requests
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset
import json
import plotly.express as px 

# ---- API Endpoints ----
BASE_API_URL = "http://mediwatchapi.mediwatch.svc.cluster.local"
API_URL = f"{BASE_API_URL}/predict"
API_GET_HISTORY = f"{BASE_API_URL}/historic_data"
SAVE_API = f"{BASE_API_URL}/save_form"

# ---- Main Title and Tabs ----
st.set_page_config(layout="wide")
st.title("🩺 Mediwatch Patient Readmission Prediction")
tab1, tab2 = st.tabs(["Predict", "Insights"])  # Add tabs as needed


# ---- Drift Analysis Function ----
def drift_analysis(snapshot):
    # Load JSON string from Evidently snapshot
    report_json_str = snapshot.json()
    report_data = json.loads(report_json_str)

    # Extract metrics
    metrics = report_data["metrics"]

    # Filter only ValueDrift entries
    value_drift = [
        {
            "feature": m["metric_id"].replace("ValueDrift(column=", "").replace(")", ""),
            "drift_score": m["value"]
        }
        for m in metrics
        if m["metric_id"].startswith("ValueDrift")
    ]

    # Convert to DataFrame
    df_drift = pd.DataFrame(value_drift)

    # Add drift flag using threshold
    drift_threshold = 0.7
    df_drift["drift_detected"] = df_drift["drift_score"] > drift_threshold

    # ✅ Interactive Table
    st.subheader("📋 Drift Table (sortable)")
    st.dataframe(df_drift.sort_values("drift_score", ascending=False), use_container_width=True)

    # ✅ Color-coded Bar Chart
    st.subheader("📈 Drift Score Chart")

    fig = px.bar(
        df_drift.sort_values("drift_score", ascending=False),
        x="feature",
        y="drift_score",
        color="drift_detected",
        color_discrete_map={True: "red", False: "green"},
        labels={"drift_score": "Drift Score", "feature": "Feature"},
        title="Feature-wise Drift Scores",
        height=600
    )
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    # ✅ CSV Export Option
    csv = df_drift.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Drift Report CSV", data=csv, file_name="drift_report.csv", mime="text/csv")



# ---- Input Form and Prediction ----
with tab1:
    st.subheader("Enter Patient Details")

    with st.form(key="predict_form"):
        # --- Numeric inputs ---
        time_in_hospital = st.slider("Time in Hospital", 0,50,0 )
        number_outpatient = st.slider("Outpatient Visits", 0,50,0)
        number_emergency = st.slider("Emergency Visits", 0,50,0)
        number_inpatient = st.slider("Inpatient Visits", 0,50,0,)

        # --- Diagnosis selection ---
        diagnosis_options = [
            "circulatory", "respiratory", "digestive", "diabetes", "injury",
            "musculoskeletal", "genitourinary", "neoplasms", "other"
        ]
        selected_diag = st.multiselect("Diagnosis Categories (max 3)", diagnosis_options, max_selections=3)
        percentage = round(1 / len(selected_diag), 3) if selected_diag else 0.0
        diagnosis_input = {f"diag_{cat}": (percentage if cat in selected_diag else 0.0) for cat in diagnosis_options}

        # --- Race, Gender, Age ---
        race = st.radio("Race", ["AfricanAmerican", "Asian", "Caucasian", "Hispanic", "Other"])
        race_flags = [race == opt for opt in ["AfricanAmerican", "Asian", "Caucasian", "Hispanic", "Other"]]

        gender = st.radio("Gender", ["Male", "Female"])
        gender_flags = {"gender_Male": gender == "Male", "gender_Female": gender == "Female"}

        age = st.slider("Age", 0, 100, 50)
        age_buckets = [False] * 10
        age_index = min(age // 10, 9)
        age_buckets[age_index] = True

        # --- Diabetes meds ---
        diabetesmed_yes = st.checkbox("On Diabetes Medication", value=True)
        change_ch = st.checkbox("Change in Medication", value=True)

        # --- Submit button ---
        submit = st.form_submit_button("Predict")

with tab2:
    st.subheader("📈 Data Drift Analysis")
    st.write("Compare the latest input to historical records to detect drift.")
    if st.button("🔍 Run Drift Analysis"):
        if "features" not in st.session_state or not st.session_state.features:
            st.error("❗ No features available for drift analysis. Please submit the form first.")
            st.stop()
        try:
                resp = requests.get(API_GET_HISTORY, timeout=15)
                resp.raise_for_status()
                if resp.status_code != 200:
                    st.error(f"Failed to fetch historical data: {resp.status_code}")
                    st.stop()
                hist = resp.json()
                     # Display selected fields
                st.subheader("📋 Data Summary")
                st.json({
                    "status": hist.get("status"),
                    "total_records": hist.get("total_records"),
                    "returned_records": hist.get("returned_records")
                })

                ref = pd.DataFrame(hist["data"])
                cur = pd.DataFrame([st.session_state.features])

                report = Report(metrics=[DataDriftPreset()])
                snapshot = report.run(reference_data=ref, current_data=cur)
                drift_analysis(snapshot)

        except Exception as e:
            st.error("Drift analysis failed.")
            st.exception(e)




# ---- Sidebar: Result ----
with st.sidebar:
    st.header("📊 Prediction Result")
    features = None
    if "data_saved" not in st.session_state:
        st.session_state.data_saved = False
    if submit:
        # Collect all features into a dictionary
        if "features" in st.session_state:
            st.session_state.features.clear()
           
        features = {
            "time_in_hospital": time_in_hospital,
            "number_outpatient": number_outpatient,
            "number_emergency": number_emergency,
            "number_inpatient": number_inpatient,
            "race_AfricanAmerican": race_flags[0],
            "race_Asian": race_flags[1],
            "race_Caucasian": race_flags[2],
            "race_Hispanic": race_flags[3],
            "race_Other": race_flags[4],
            **gender_flags,
            "age_0_10": age_buckets[0],
            "age_10_20": age_buckets[1],
            "age_20_30": age_buckets[2],
            "age_30_40": age_buckets[3],
            "age_40_50": age_buckets[4],
            "age_50_60": age_buckets[5],
            "age_60_70": age_buckets[6],
            "age_70_80": age_buckets[7],
            "age_80_90": age_buckets[8],
            "age_90_100": age_buckets[9],
            "change_Ch": change_ch,
            "change_No": not change_ch,
            "diabetesMed_No": not diabetesmed_yes,
            "diabetesMed_Yes": diabetesmed_yes,
            **diagnosis_input
        }
        st.session_state.features = features  # Persist for drift analysis
        st.session_state.data_saved = False  # Re-enable save for new input
        try:
            response = requests.post(API_URL, json=features, timeout=30)
            response.raise_for_status()
            result = response.json()

            prediction = result.get("prediction", [None])[0]
            summary = result.get("summary", ["No summary returned"])[0]
            confidence = result.get("confidence_percent", [None])[0]

            st.session_state.prediction = prediction

            st.success(f"Class: {prediction}")
            st.info(f"Summary: {summary}")
            if confidence is not None:
                st.caption(f"Confidence: {confidence}%")

        except Exception as e:
            st.error("Prediction failed.")
            st.error(str(e))

    # Save form data as row in a CSV file
    if st.button("💾 Save Input for Training"):
        features = st.session_state.get("features", None)
        if not features:
            st.warning("❗ No features to save. Please submit the form first.")
            st.stop()
        prediction = st.session_state.get("prediction", None)
        features.update({"admited_value": float(prediction)})  # Add prediction to features
        try:
            save_response = requests.post(SAVE_API, json=features, timeout=15)
            save_result = save_response.json()
            if save_result.get("status") == "success":
                st.sidebar.success("✅ Data saved to server.")
                st.session_state.data_saved = True
            else:
                st.sidebar.error(f"❌ Save failed: {save_result}")
        except Exception as e:
            st.sidebar.error(f"❌ Save API error: {e}")

