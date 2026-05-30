import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# Database Connection
conn = sqlite3.connect("patients.db", check_same_thread=False)
cursor = conn.cursor()

# Create Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
''')
conn.commit()

# Health Prediction Logic
def predict_health(glucose, haemoglobin, cholesterol):
    
    if glucose > 140:
        return "High Diabetes Risk"
    
    elif cholesterol > 200:
        return "High Cholesterol Risk"
    
    elif haemoglobin < 12:
        return "Possible Anemia"
    
    else:
        return "Normal Health Condition"

# App Title
st.title("Health Prediction Application")

menu = ["Add Patient", "View Patients", "Update Patient", "Delete Patient"]
choice = st.sidebar.selectbox("Menu", menu)

# Add Patient
if choice == "Add Patient":
    st.subheader("Add Patient Details")

    name = st.text_input("Full Name")
    dob = st.date_input("Date of Birth", min_value=date(1950,1,1), max_value=date.today())
    email = st.text_input("Email Address")

    glucose = st.number_input("Glucose", min_value=0.0)
    haemoglobin = st.number_input("Haemoglobin", min_value=0.0)
    cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Predict & Save"):

        if "@" not in email:
            st.error("Invalid Email Address")

        else:
            remarks = predict_health(glucose, haemoglobin, cholesterol)

            cursor.execute('''
            INSERT INTO patients
            (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''',
            (name, str(dob), email, glucose, haemoglobin, cholesterol, remarks))

            conn.commit()

            st.success("Patient Added Successfully")
            st.write("Prediction:", remarks)

# View Patients
elif choice == "View Patients":
    st.subheader("Patient Records")

    data = pd.read_sql("SELECT * FROM patients", conn)
    st.dataframe(data)

# Update Patient
elif choice == "Update Patient":
    st.subheader("Update Patient Record")

    patient_id = st.number_input("Enter Patient ID", min_value=1)

    new_name = st.text_input("New Name")
    new_email = st.text_input("New Email")

    if st.button("Update"):
        cursor.execute('''
        UPDATE patients
        SET full_name=?, email=?
        WHERE id=?
        ''', (new_name, new_email, patient_id))

        conn.commit()
        st.success("Updated Successfully")

# Delete Patient
elif choice == "Delete Patient":
    st.subheader("Delete Patient Record")

    patient_id = st.number_input("Enter Patient ID to Delete", min_value=1)

    if st.button("Delete"):
        cursor.execute("DELETE FROM patients WHERE id=?", (patient_id,))
        conn.commit()

        st.success("Deleted Successfully")