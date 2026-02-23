# -------------------------------------------------------- #
# --------------------- Libraries ------------------------ #
# -------------------------------------------------------- #
import streamlit as st
import joblib
import pandas as pd
import numpy as np
import os
from datetime import datetime, timezone

from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier

# -------------------------------------------------------- #
# ----------- Data Mapping and Model Constants ----------- #
# -------------------------------------------------------- #
FEATURES_COLS = ['Age', 'WBC_Count', 'Protein_Level', 'Glucose_Level',
             'Hemoglobin', 'WBC_Blood_Count', 'Platelets', 'CRP_Level',
             'Gender_Male', 'Pathogen_Present_Yes']
NUMERICAL_COLS = ['Age', 'WBC_Count', 'Protein_Level', 'Glucose_Level',
                  'Hemoglobin', 'WBC_Blood_Count', 'Platelets', 'CRP_Level']
DIAGNOSIS_MAP = {0: 'Bacterial', 1: 'Unknown', 2: 'Viral'}
RISK_MAP = {0: 'High Risk', 1: 'Low Risk', 2: 'Medium Risk'}


@st.cache_resource
def load_models():
    """Models and scaler load"""
    try:
        scaler = joblib.load('models/meningitis_scaler.joblib')
        diag_model = joblib.load('models/meningitis_diagnosis_model.joblib')
        risk_model = joblib.load('models/meningitis_risk_model.joblib')
        
        return scaler, diag_model, risk_model
    except FileNotFoundError:
        st.error("Error: Unable to load model/scaler files.")
        return None, None, None
    except Exception as e:
        st.error(f"An error occurred while loading the models: {e}")
        return None, None, None


def inference(subject_data_dict, scaler, diag_model, risk_model):
    """Model prediction"""
    df_raw = pd.DataFrame([subject_data_dict])
    df_encoded = pd.get_dummies(df_raw, columns=['Gender', 'Pathogen_Present'], drop_first=True)
    
    for col in ['Gender_Male', 'Pathogen_Present_Yes']:
        if col not in df_encoded.columns:
            df_encoded[col] = 0
            
    X_input = df_encoded[NUMERICAL_COLS + ['Gender_Male', 'Pathogen_Present_Yes']]

    X_scaled = X_input.copy()
    X_scaled[NUMERICAL_COLS] = scaler.transform(X_input[NUMERICAL_COLS])
    X_final = X_scaled[FEATURES_COLS]

    diag_pred = diag_model.predict(X_final)
    risk_pred = risk_model.predict(X_final)
    
    diagnosis = DIAGNOSIS_MAP.get(diag_pred[0], "No diagnosis available.")
    risk_level = RISK_MAP.get(risk_pred[0], "No risk evaluation available.")
    
    # ----------- Logs Section ------------ #
    pod_name = os.getenv('HOSTNAME', 'unknown_pod')
    LOG_FILE = f'/app/logs/meningitis_app_{pod_name}.log'

    timestamp = datetime.now(timezone.utc).isoformat()
    diag_label = DIAGNOSIS_MAP.get(int(diag_pred[0]), str(diag_pred[0]))
    risk_label = RISK_MAP.get(int(risk_pred[0]), str(risk_pred[0]))

    result = f"{timestamp}\tinput={subject_data_dict}\tdiag={diag_label}\trisk={risk_label}"
    
    if not os.path.exists('/app/logs'):
        os.makedirs('/app/logs', exist_ok=True)

    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(result + '\n')
    
    return diagnosis, risk_level

# --------------------------------- #
# --------- STREAMLIT APP --------- #
# --------------------------------- #

st.set_page_config(page_title="Meningitis Prediction App", layout="centered")

st.title('Meningitis Prediction')
st.markdown("" \
    "Meningitis is acute or chronic inflammation of the protective membranes covering the brain and spinal cord, collectively " \
    "called the meninges. The most common symptoms are fever, intense headache, vomiting and neck stiffness and occasionally " \
    "photophobia. Other symptoms include confusion or altered consciousness, nausea, and an inability to tolerate loud noises. " \
    "Young children often exhibit only nonspecific symptoms, such as irritability, drowsiness, or poor feeding. " \
    "A non-blanching rash (a rash that does not fade when a glass is rolled over it) may also be present. ")
st.markdown("This application predicts the diagnosis (Bacterial, Viral, Unknown) and the risk level (High, Low, Moderate) based on the clinical parameters provided. This is a sample application and cannot replace medical advice. ")

st.markdown("### Medical References")

img1_path = os.path.join("data", "symptoms-of-meningitis.jpg")
if os.path.exists(img1_path):
    st.image(img1_path, caption="Meningitis Symptoms", use_container_width=True)
else:
    st.error("Immagine sintomi non trovata in 'data/symptoms-of-meningitis.jpg'")

st.write("") 

img2_path = os.path.join("data", "meningitis-diagnosis.jpg")
if os.path.exists(img2_path):
    st.image(img2_path, caption="Meningitis Diagnosis & Risks", use_container_width=True)
else:
    st.error("Immagine diagnosi non trovata in 'data/meningitis-diagnosis.jpg'")

scaler, diag_model, risk_model = load_models()

with st.container():

    st.header('Patient Informations')
    
    # -------- Patient Information ------- #
    col_a, col_b = st.columns(2)
    with col_a:
        age = st.number_input("Age", 0, 150, 20, help="Patient Age.")
    with col_b:
        gender = st.selectbox("Gender", ['Female', 'Male'], help="Patient Gender.")

    st.markdown('---')
    
    st.header('Cerebrospinal Fluid Analysis (CSF)')

    # ------------- CSF Data ------------- #
    col_c, col_d = st.columns(2)
    with col_c:
        wbc_count = st.number_input("CSF White Blood Cell (WBC_Count)", 100, 30000, 9000, help="White blood cell count in cerebrospinal fluid.")
        protein_level = st.number_input("CSF Protein (Protein_Level)", 1, 300, 100, help="Protein level in cerebrospinal fluid.")
    with col_d:
        glucose_level = st.number_input("CSF Glucose  (Glucose_Level)", 1, 150, 60, help="Glucose Level in cerebrospinal fluid.")
        pathogen_present = st.selectbox("Pathogen_Present", ['No', 'Yes'], help="Pathogen presence indication.")

    st.markdown('---')
    
    st.header('Blood Test Results')

    # --------- Blood Test Results ------- #
    col_e, col_f = st.columns(2)
    with col_e:
        hemoglobin = st.number_input("Hemoglobin", 0, 20, 14, help="Blood Hemoglobin Level.")
        platelets = st.number_input("Platelets", 10000, 400000, 200000, help="Blood platelets level.")
    with col_f:
        wbc_blood_count = st.number_input("WBC_Blood_Count", 1000, 30000, 7000, help="White Blood Cell Count.")
        crp_level = st.number_input("C Reactive Protein Level (CRP_Level)", 0, 100, 10, help="C Reactive Protein Level (CRP).")


subject_data_dict = {
    'Age': age,
    'Gender': gender,
    'WBC_Count': wbc_count,
    'Protein_Level': protein_level,
    'Glucose_Level': glucose_level,
    'Pathogen_Present': pathogen_present,
    'Hemoglobin': hemoglobin,
    'WBC_Blood_Count': wbc_blood_count,
    'Platelets': platelets,
    'CRP_Level': crp_level
}

# ----------------------------------- #
# --------- MAIN APP LOGIC ---------- #
# ----------------------------------- #

col_btn_l, col_btn_c, col_btn_r = st.columns([1, 4, 1])

if diag_model is not None and risk_model is not None:
    if st.button('Risk and Diagnosis Classification', use_container_width=True, type="primary"):
        with st.spinner('Machine Learning Model Execution...'):
            diagnosis, risk_level = inference(subject_data_dict, scaler, diag_model, risk_model)

        st.markdown("## :mag: Classification Result")
        
        if risk_level == 'High Risk':
            risk_style = f"<p style='color: red; font-size: 24px; font-weight: bold;'>{risk_level}</p>"
        elif risk_level == 'Low Risk':
            risk_style = f"<p style='color: green; font-size: 24px; font-weight: bold;'>{risk_level}</p>"
        else:
            risk_style = f"<p style='color: orange; font-size: 24px; font-weight: bold;'>{risk_level}</p>"
        
        st.write("### Predicted Risk Level:")
        st.markdown(risk_style, unsafe_allow_html=True)
        
        st.write("### Predicted Diagnosis:")
        st.info(f"The model predicts an etiology: **{diagnosis}**")
        
st.markdown("---")
st.warning("DISCLAIMER: These results are generated by a Machine Learning model and do not constitute a medical diagnosis. Always consult a healthcare professional.")