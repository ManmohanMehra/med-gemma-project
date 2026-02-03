import os
from huggingface_hub import hf_hub_download
from llama_cpp import Llama

class MedGemmaPredictor:
    def __init__(self):
        self.model = None

    def load_model(self):
        print(f"⚙️  Loading Quantized Model...")
        model_path = hf_hub_download(
            repo_id="bartowski/gemma-2-2b-it-GGUF", 
            filename="gemma-2-2b-it-Q4_K_M.gguf",
            token=os.getenv("HF_TOKEN")
        )
        self.model = Llama(
            model_path=model_path,
            n_ctx=2048,
            verbose=False
        )
        print(f"✅ Model loaded!")

    def predict(self, clinical_notes: str, symptoms: list) -> dict:
        if not self.model:
            raise ValueError("Model not loaded!")

        symptom_str = ", ".join(symptoms)
        
        # --- PROMPT ENGINEERING ---
        # We explicitly tell the model strictly how to format the answer
        prompt = f"""<start_of_turn>user
You are an expert medical assistant. Analyze the patient data below.
        
Patient Data:
- Symptoms: {symptom_str}
- Notes: {clinical_notes}

Task:
1. Write a concise "Clinical Summary" (max 3 sentences).
2. List 3 specific "Recommended Actions" (tests or referrals).

Format your response EXACTLY like this:
SUMMARY: [Your summary here]
###
ACTIONS:
- [Action 1]
- [Action 2]
- [Action 3]
<end_of_turn>
<start_of_turn>model
"""

        # Run Inference with slightly more tokens to prevent cutoff
        output = self.model(
            prompt,
            max_tokens=300, 
            stop=["<end_of_turn>"], 
            echo=False
        )
        
        raw_text = output["choices"][0]["text"].strip()
        
        # --- PARSING LOGIC (The "Engineering" part) ---
        # We split the text based on our special '###' separator
        summary = "Summary generation failed."
        actions = []

        try:
            parts = raw_text.split("###")
            
            # Extract Summary
            if len(parts) > 0:
                summary = parts[0].replace("SUMMARY:", "").strip()
            
            # Extract Actions
            if len(parts) > 1:
                actions_text = parts[1].replace("ACTIONS:", "").strip()
                # Split by newlines and clean up bullet points
                actions = [line.strip("- ").strip() for line in actions_text.split("\n") if line.strip()]
        except Exception as e:
            print(f"Parsing Error: {e}")
            summary = raw_text # Fallback to raw text if parsing fails

        return {
            "summary": summary,
            "actions": actions
        }

predictor = MedGemmaPredictor()