import streamlit as st
from streamlit_mic_recorder import mic_recorder
import requests
import json
import os

API_URL = os.getenv("API_URL", "http://localhost:8000/triage")

# 1. Config
st.set_page_config(page_title="Med-Gemma Triage", page_icon="🏥")

# 2. The UI Layout
st.title("🏥 Med-Gemma: Clinical Triage Assistant")

# Add a voice recording section
st.subheader("Dictate Symptoms")
audio = mic_recorder(
    start_prompt="⏺️ Start Dictation",
    stop_prompt="⏹️ Stop",
    key='recorder'
)

# Process the audio if recorded
if audio:
    with st.spinner("Transcribing medical dictation..."):
        # Send audio bytes to our new /transcribe endpoint
        files = {'file': audio['bytes']}
        response = requests.post(f"{st.secrets['API_URL']}/transcribe", files=files)
        
        if response.status_code == 200:
            transcription = response.json().get("transcription")
            # Fill the symptoms box with the transcription
            st.session_state.symptoms = transcription
            st.success("Transcription complete!")

st.markdown("---")  

col1, col2 = st.columns(2)

with col1:
    st.header("Patient Intake")
    p_id = st.text_input("Patient ID", value="PT-2024-001")
    symptoms_input = st.text_input("Symptoms (comma separated)", value="Fever, Cough")
    notes = st.text_area("Clinical Notes", height=200, value="Patient complains of continuous coughing...")
    
    submit_btn = st.button("Generate Triage Report", type="primary")

# 3. The Logic (Client connecting to Server)
with col2:
    st.header("AI Analysis")
    
    if submit_btn:
        with st.spinner("Consulting Med-Gemma Engine..."):
            try:
                # This is the "Backend Engineering" connection
                payload = {
                    "patient_id": p_id,
                    "clinical_notes": notes,
                    "symptoms": [s.strip() for s in symptoms_input.split(",")]
                }
                
                # Talking to your Docker Container
                response = requests.post(API_URL, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Display Results nicely
                    st.success(f"Analysis Complete (Confidence: {data['confidence_score']})")
                    
                    st.subheader("📋 Clinical Summary")
                    st.info(data['summary'])
                    
                    st.subheader("✅ Recommended Actions")
                    for action in data['recommended_actions']:
                        st.write(f"- {action}")
                        
                    with st.expander("Debug Raw JSON"):
                        st.json(data)
                else:
                    st.error(f"Error {response.status_code}: {response.text}")
            except Exception as e:
                st.error(f"Connection Failed: Is the Docker container running? \n\nError: {e}")