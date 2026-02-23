# ------------------------------------------------------------- #
# ------------------------ Libraries -------------------------- #
# ------------------------------------------------------------- #
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, accuracy_score
import numpy as np
import joblib

# ---------------- Dataset Loading ----------------- #
df = pd.read_csv('data/meningitis.csv')

# ------------ Features Preparation (X) ------------ #
all_features = ['Age', 'Gender', 'WBC_Count', 'Protein_Level', 'Glucose_Level',
                'Pathogen_Present', 'Hemoglobin', 'WBC_Blood_Count', 'Platelets', 'CRP_Level']
X = df[all_features]

# ---------------- One-Hot Encoding ---------------- #
X_encoded = pd.get_dummies(X, columns=['Gender', 'Pathogen_Present'], drop_first=True)

# -------------- Numeric Data Scaling -------------- #
numerical_cols = ['Age', 'WBC_Count', 'Protein_Level', 'Glucose_Level',
                  'Hemoglobin', 'WBC_Blood_Count', 'Platelets', 'CRP_Level']
scaler = StandardScaler()
X_encoded[numerical_cols] = scaler.fit_transform(X_encoded[numerical_cols])

joblib.dump(scaler, 'models/meningitis_scaler.joblib')

# ----------------------------------------------------------------------- #
# ------------------ MODEL 1: DIAGNOSIS CLASSIFICATION ------------------ #
# ----------------------------------------------------------------------- #

# -------------------- Label Encoding for Diagnosis --------------------- #
y_diagnosis = df['Diagnosis']
le_diagnosis = LabelEncoder()
y_diagnosis_encoded = le_diagnosis.fit_transform(y_diagnosis)
diagnosis_mapping = dict(zip(le_diagnosis.transform(le_diagnosis.classes_), le_diagnosis.classes_))

# ----------------------- Data Split for Diagnosis ---------------------- #
X_train_diag, X_test_diag, y_train_diag, y_test_diag = train_test_split(
    X_encoded, y_diagnosis_encoded, test_size=0.2, random_state=42, stratify=y_diagnosis_encoded
)

# ------------- Neural Network Definition and Training for Diagnosis ------------- #
nn_model_diag = MLPClassifier(hidden_layer_sizes=(100, 50), max_iter=500, random_state=42, activation='relu')
nn_model_diag.fit(X_train_diag, y_train_diag)

# -------------------------- Model Saving -------------------------- #
joblib.dump(nn_model_diag, 'models/meningitis_diagnosis_model.joblib')

# ----------------------- Diagnosis Evaluation ----------------------- #
y_pred_diag = nn_model_diag.predict(X_test_diag)
accuracy_diag = accuracy_score(y_test_diag, y_pred_diag)
report_diag = classification_report(y_test_diag, y_pred_diag, target_names=le_diagnosis.classes_, output_dict=True)

# -------------------------------------------------------------- #
# ------------- MODEL 2: RISK LEVEL CLASSIFICATION ------------- #
# -------------------------------------------------------------- #

# -------------------- Label Encoding for Risk Level --------------------- #
y_risk = df['Risk_Level']
le_risk = LabelEncoder()
y_risk_encoded = le_risk.fit_transform(y_risk)
risk_mapping = dict(zip(le_risk.transform(le_risk.classes_), le_risk.classes_))

# ----------------------- Data Split for Risk Level ---------------------- #
X_train_risk, X_test_risk, y_train_risk, y_test_risk = train_test_split(
    X_encoded, y_risk_encoded, test_size=0.2, random_state=42, stratify=y_risk_encoded
)

# ------------ Neural Network Definition and Training for Risk Level ------------- #
nn_model_risk = MLPClassifier(hidden_layer_sizes=(100, 50), max_iter=500, random_state=42, activation='relu')
nn_model_risk.fit(X_train_risk, y_train_risk)

# -------------------------- Model Saving -------------------------- # 
joblib.dump(nn_model_risk, 'models/meningitis_risk_model.joblib')

# -------------------------- Risk Evaluation -------------------------- #
y_pred_risk = nn_model_risk.predict(X_test_risk)
accuracy_risk = accuracy_score(y_test_risk, y_pred_risk)
report_risk = classification_report(y_test_risk, y_pred_risk, target_names=le_risk.classes_, output_dict=True)

# -------------------------------------------------------------- #
# ---------------------- Result Printing ----------------------- #
# -------------------------------------------------------------- #

print("=====================================================================")
print("MODEL 1 RESULTS: DIAGNOSIS CLASSIFICATION")
print(f"Diagnosis Mapping: {diagnosis_mapping}")
print("=====================================================================")
print("\nAccuracy (Diagnosis): {:.4f}".format(accuracy_diag))
print("\nClassification Report (Diagnosis):\n")
print(pd.DataFrame(report_diag).transpose().to_markdown(numalign="left", stralign="left"))

print("\n\n=====================================================================")
print("MODEL 2 RESULTS: RISK LEVEL CLASSIFICATION")
print(f"Risk Level Mapping: {risk_mapping}")
print("=====================================================================")
print("\nAccuracy (Risk_Level): {:.4f}".format(accuracy_risk))
print("\nClassification Report (Risk_Level):\n")
print(pd.DataFrame(report_risk).transpose().to_markdown(numalign="left", stralign="left"))