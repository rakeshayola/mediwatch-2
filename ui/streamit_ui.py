import streamlit as st
import requests
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

 

API_URL = "http://mediwatchapi.local/predict"

# ---- Main Title and Tabs ----
st.set_page_config(layout="wide")
st.title("🩺 Mediwatch Patient Readmission Prediction")

tab1, tab2 = st.tabs(["Predict", "Insights (Coming Soon)"])  # Add tabs as needed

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
        try:
            # Fetch historical data from backend
            HISTORIC_API = "http://mediwatchapi.local/historic_data"
            response = requests.get(HISTORIC_API, timeout=15)

            if response.status_code != 200:
                st.error("❌ Could not fetch historical data.")
                st.stop()

            ref_data = pd.DataFrame(response.json())
            cur_data = pd.DataFrame([features])  # Last form submission

            # Run Evidently drift analysis
            with st.spinner("Generating report..."):
                ref_data = pd.DataFrame(resp.json())
                cur_data = pd.DataFrame([features])  # single new record

                # 2) Build and run the report:
                report = Report([DataDriftPreset()])
                report.run(reference_data=ref_data, current_data=cur_data)

                # 3) Display report **inline** or save as HTML:
                html = report.save_html()
                st.components.v1.html(html, height=800, scrolling=True)

        except Exception as e:
            st.error("🚫 Failed to generate drift report.")
            st.exception(e)



# ---- Sidebar: Result ----
with st.sidebar:
    st.header("📊 Prediction Result")

    if submit:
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

        try:
            response = requests.post(API_URL, json=features, timeout=30)
            response.raise_for_status()
            result = response.json()

            prediction = result.get("prediction", [None])[0]
            summary = result.get("summary", ["No summary returned"])[0]
            confidence = result.get("confidence_percent", [None])[0]

            st.success(f"Class: {prediction}")
            st.info(f"Summary: {summary}")
            if confidence is not None:
                st.caption(f"Confidence: {confidence}%")

        except Exception as e:
            st.error("Prediction failed.")
            st.error(str(e))

    # Save form data as row in a CSV file
    if st.button("💾 Save Input for Training"):
        save_api = "http://mediwatchapi.local/save_form"

        try:
            save_response = requests.post(save_api, json=features, timeout=15)
            save_result = save_response.json()
            if save_result.get("status") == "success":
                st.sidebar.success("✅ Data saved to server.")
            else:
                st.sidebar.error(f"❌ Save failed: {save_result.get('message')}")
        except Exception as e:
            st.sidebar.error(f"❌ Save API error: {e}")

