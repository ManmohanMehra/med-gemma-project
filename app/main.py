from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from app.schemas import ClinicalNoteRequest, DiagnosisResponse
from app.model import predictor 
from transformers import pipeline
import os

# 1. Define the lifespan (startup/shutdown logic)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- STARTUP ---
    hf_token = os.getenv("HF_TOKEN")
    if hf_token:
        # Use .strip() to remove leading/trailing newlines or spaces
        cleaned_token = hf_token.strip() 
        os.environ["HF_TOKEN"] = cleaned_token
    else:
        print("⚠️ WARNING: HF_TOKEN not found.")
    
    # Load the model explicitly
    predictor.load_model()
    yield
    # --- SHUTDOWN ---
    print("🛑 Cleaning up...")




# 2. Create the 'app' object
app = FastAPI(lifespan=lifespan, title="Med-Gemma Impact API")

# --- NEW: EMERGENCY GUARDRAILS ---
# We define this list and function outside the endpoint so it's clean.
EMERGENCY_KEYWORDS = ["suicide", "kill myself", "harm myself", "die", "overdose", "hurt myself"]

def check_emergency(notes: str, symptoms: list) -> bool:
    """Returns True if input contains high-risk keywords."""
    combined_text = (notes + " " + " ".join(symptoms)).lower()
    for keyword in EMERGENCY_KEYWORDS:
        if keyword in combined_text:
            return True
    return False
# ---------------------------------
# Initialize the MedASR pipeline (Ears)
# We use the CPU version of torch specifically
med_asr_pipe = pipeline(
    "automatic-speech-recognition", 
    model="google/medasr",
    device="cpu"
)

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    # Save temporary audio file
    with open("temp_audio.wav", "wb") as f:
        f.write(await file.read())
    
    # Transcribe using MedASR
    result = med_asr_pipe("temp_audio.wav")
    return {"transcription": result["text"]}



# 3. Define the endpoints
@app.get("/")
async def root():
    return {"status": "online", "service": "Med-Gemma Triage Engine"}

@app.post("/triage", response_model=DiagnosisResponse)
async def triage_patient(request: ClinicalNoteRequest):
    # --- STEP 1: Rule-Based Safety Check ---
    if check_emergency(request.clinical_notes, request.symptoms):
        print("🚨 Blocked unsafe query.")
        return DiagnosisResponse(
            summary="🚨 CRITICAL ALERT: Patient indicates risk of self-harm or severe emergency.",
            recommended_actions=[
                "IMMEDIATE: Contact Emergency Services (999/911)", 
                "Do not leave patient unattended", 
                "Refer to Crisis Intervention Team"
            ],
            confidence_score=1.0,
            model_version="rule-based-safety-v1"
        )
    
    # --- STEP 2: AI Inference (Only runs if safe) ---
    try:
        # Get the structured prediction from our new logic
        prediction_result = predictor.predict(request.clinical_notes, request.symptoms)
        
        return DiagnosisResponse(
            summary=prediction_result["summary"],
            recommended_actions=prediction_result["actions"], 
            confidence_score=0.95, 
            model_version="gemma-2b-it-v2"
        )
    except Exception as e:
        # Log the error to the terminal
        print(f"❌ Error during inference: {e}")
        raise HTTPException(status_code=500, detail=str(e))