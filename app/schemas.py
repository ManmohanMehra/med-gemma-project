from pydantic import BaseModel
from typing import List, Optional

# INPUT: What the doctor/user sends us
class ClinicalNoteRequest(BaseModel):
    patient_id: str
    clinical_notes: str
    symptoms: List[str]

# OUTPUT: What we promise to return
class DiagnosisResponse(BaseModel):
    summary: str
    recommended_actions: List[str]
    confidence_score: float
    model_version: str