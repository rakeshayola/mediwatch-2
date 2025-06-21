import streamlit as st
import requests

API_URL = "http://mediwatchapi.local/predict"

st.title("Mediwatch Patent return possibility prediction..")
st.write("This application predicts the possibility of a patient returning to the hospital based on various features. "
    "Please fill in the details below to get predictions.")


with st.form(key="predict_form"):
    time_in_hospital = st.number_input("Time in Hospital", min_value=0)
    number_outpatient = st.number_input("Number of Outpatient Visits", min_value=0)
    number_emergency = st.number_input("Number of Emergency Visits", min_value=0)
    number_inpatient = st.number_input("Number of Inpatient Visits", min_value=0)
    
    
    data = {1: "Option A", 2: "Option B", 3: "Option C"}
    # Use st.selectbox with format_func to display labels instead of keys
    diag_value = st.selectbox("Diagnosis Code:", options=data.keys(), format_func=lambda x: data[x])
    
    genre = st.radio(
    "What is the race of the patient?",
    ["AfricanAmerican", "Asian", "Caucasian", "Hispanic", "Other"],
     index=3,  # Default to Others     
    )

    race_list = [False for i in range(0, 5)]
    if genre == "AfricanAmerican":
       race_list[0] = True
    elif genre == "Asian":
       race_list[1] = True
    elif genre == "Caucasian":
        race_list[2] = True
    elif genre == "Hispanic":
        race_list[3] = True
    else:
        race_list[4] = True
        
    gender= st.radio(
    "What is the gender of the patient?",
    ["Male", "Female"],
     index=0,  # Default to Male
    )
    age = st.slider("How old is the patient?", 0, 100, 1)
    age_list =[False  for i in range(0, 10)]
    if age < 10:
        age_list[0] = True
    elif age < 20:
        age_list[1] = True
    elif age < 30:
        age_list[2] = True
    elif age < 40:
        age_list[3] = True
    elif age < 50:
        age_list[4] = True
    elif age < 60:
        age_list[5] = True
    elif age < 70:        
        age_list[6] = True
    elif age < 80:
        age_list[7] = True
    elif age < 90:
        age_list[8] = True
    elif age < 100:
        age_list[9] = True
    else:
        st.error("Age must be between 0 and 100.")
    diabetesmed_yes = st.checkbox("The patent is on diabetes medicine:", value=True)
    change_ch = st.checkbox("Any change in current Diabatic medicine", value=True)
    submit = st.form_submit_button("Predict")

if submit:
    features = {
        "time_in_hospital": time_in_hospital,
        "number_outpatient": number_outpatient,
        "number_emergency": number_emergency,
        "number_inpatient": number_inpatient,
        "diag_value": diag_value,
        "race_AfricanAmerican": race_list[0],
        "race_Asian": race_list[1],
        "race_Caucasian": race_list[2],
        "race_Hispanic": race_list[3],
        "race_Other": race_list[4],
        "gender_Female": gender == "Female",
        "gender_Male": gender == "Male",
        "age_0_10": age_list[0],
        "age_10_20": age_list[1],
        "age_20_30": age_list[2],
        "age_30_40": age_list[3],
        "age_40_50": age_list[4],
        "age_50_60": age_list[5],
        "age_60_70": age_list[6],
        "age_70_80": age_list[7],
        "age_80_90": age_list[8],
        "age_90_100": age_list[9],
        "change_Ch": change_ch,
        "change_No": not change_ch,
        "diabetesMed_No": not diabetesmed_yes,
        "diabetesMed_Yes": diabetesmed_yes
    }
    st.write("Features to be sent for prediction:")
    st.json(features)

    try:
        response = requests.post(API_URL, json=features, timeout=30)
        response.raise_for_status()
        result = response.json()

        predictions = result.get("prediction", [])
        summaries = result.get("summary", [])

        if not predictions:
            st.warning("No predictions returned by the API.")
        else:
            for i, (pred, summ) in enumerate(zip(predictions, summaries), start=1):
                st.success(f"Prediction #{i}: Class = {pred}")
                st.info(f"Summary #{i}: {summ}")

    except Exception as e:
        st.error(f"Prediction failed: {e}")
        st.error("An error occurred while making the prediction. Please check the API URL and your input values.")
        st.error("If the problem persists, please contact support.")
        st.error("Ensure that the API is running and accessible.")