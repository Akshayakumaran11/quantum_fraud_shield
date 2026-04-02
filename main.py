"""
Quantum-Safe Elderly Fraud Shield - Main Application
Entry point for the FastAPI application.
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os
import shutil

from services.voice_processor import extract_voice_features
from services.fraud_detector import FraudDetector
from services.behavior_analyzer import BehaviorAnalyzer
from services.risk_scorer import calculate_risk_score, classify_risk, make_decision
from services.security_layer import encrypt_and_hash_log
from database.logger import save_log

# Initialize FastAPI app
app = FastAPI(
    title="Quantum-Safe Elderly Fraud Shield",
    description="AI-powered scam call detection system for elderly protection",
    version="1.0.0"
)

# ✅ CORS Fix — allows the HTML website to call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # Allow all origins (including file:// from local HTML)
    allow_methods=["*"],       # Allow POST, GET, etc.
    allow_headers=["*"],       # Allow all headers
)

# Initialize ML model (trained once at startup)
fraud_detector = FraudDetector()
fraud_detector.train()

# Initialize behavior analyzer (tracks call history in memory)
behavior_analyzer = BehaviorAnalyzer()


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "running", "system": "Quantum-Safe Elderly Fraud Shield"}


@app.post("/analyze_call")
async def analyze_call(
    audio_file: UploadFile = File(...),
    caller_id: str = Form(...),
    call_type: str = Form(...)
):
    """
    Main endpoint to analyze an incoming call for fraud.

    Accepts:
        - audio_file: WAV or MP3 audio file of the call
        - caller_id: Phone number or ID of the caller
        - call_type: 'voice' or 'video'

    Returns:
        JSON with risk_score, risk_level, and decision
    """

    # Validate call_type input
    if call_type not in ["voice", "video"]:
        raise HTTPException(status_code=400, detail="call_type must be 'voice' or 'video'")

    # Validate file format
    allowed_extensions = [".wav", ".mp3"]
    file_ext = os.path.splitext(audio_file.filename)[-1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Only .wav and .mp3 files are supported")

    # Save uploaded audio to a temp file for processing
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
        shutil.copyfileobj(audio_file.file, tmp)
        tmp_path = tmp.name

    try:
        # --- STEP 1: Extract Voice Features ---
        features = extract_voice_features(tmp_path)

        # --- STEP 2: Fraud Detection (ML Model) ---
        voice_score = fraud_detector.predict_scam_probability(features)

        # --- STEP 3: Behavior Analysis ---
        behavior_score = behavior_analyzer.analyze(caller_id)

        # --- STEP 4: Risk Scoring ---
        final_risk = calculate_risk_score(voice_score, behavior_score)

        # --- STEP 5: Classify Risk Level ---
        risk_level = classify_risk(final_risk)

        # --- STEP 6: Decision Engine ---
        decision = make_decision(risk_level)

        # --- STEP 7: Encrypt & Hash the Log (Quantum-Safe Simulation) ---
        encrypted_log = encrypt_and_hash_log({
            "caller_id": caller_id,
            "call_type": call_type,
            "voice_score": voice_score,
            "behavior_score": behavior_score,
            "risk_score": final_risk,
            "risk_level": risk_level,
            "decision": decision
        })

        # --- STEP 8: Save Log to Database ---
        save_log(caller_id, final_risk, risk_level, decision, encrypted_log)

        # --- STEP 9: Return JSON Response with full breakdown ---
        return JSONResponse(content={
            "risk_score": round(final_risk, 4),
            "risk_level": risk_level,
            "decision": decision,
            "breakdown": {
                "voice_score": round(voice_score, 4),
                "behavior_score": round(behavior_score, 4),
                "voice_weight": 0.6,
                "behavior_weight": 0.4,
                "call_count": behavior_analyzer.call_count[caller_id],
                "known_caller": caller_id in behavior_analyzer.known_callers
            }
        })

    finally:
        # Clean up the temporary file
        os.remove(tmp_path)
