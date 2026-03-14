from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import database
import analyzer
import trust_engine
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
import hashlib
import os

app = FastAPI(title="DeepTrust AI - Production Backend")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ENDPOINTS ---

@app.post("/analyze")
async def analyze_production_media(
    media_type: str = Form(...),
    file: UploadFile = File(...),
    user_email: str = Form("anonymous@deeptrust.ai")
):
    """
    Advanced deepfake analysis pipeline with provenance tracking and trust scoring.
    """
    try:
        # 1. Identify User
        user = database.get_or_create_user(user_email)
        user_id = user['id']
        
        # 2. Extract Basic Info & Calculate Hash for Provenance
        file_name = file.filename
        content = await file.read()
        file_size = len(content)
        file_hash = hashlib.sha256(content).hexdigest()
        
        # 3. Create Media Upload Record
        upload = database.create_media_upload(user_id, file_name, media_type, file_size, file_hash)
        upload_id = upload['id']
        
        # 4. Extract Metadata & Provenance Tracking
        metadata = analyzer.DeepTrustAnalyzer.extract_metadata(file_name, file_size, media_type)
        database.save_provenance_history(upload_id, metadata)
        
        # 5. Run Signal Analysis Pipeline
        signals = []
        is_fake = False
        if "image" in media_type:
            signals, is_fake = analyzer.DeepTrustAnalyzer.analyze_image_signals(file_name, file_size)
        elif "video" in media_type:
            signals, is_fake = analyzer.DeepTrustAnalyzer.analyze_video_signals(file_name, file_size)
        elif "audio" in media_type:
            signals, is_fake = analyzer.DeepTrustAnalyzer.analyze_audio_signals(file_name, file_size)
        
        # 6. Trust Score Engine Processing
        te = trust_engine.TrustScoreEngine()
        trust_data = te.calculate_score(metadata, signals, media_type)
        
        # 7. Generate Explainable Summary
        summary = te.generate_summary(trust_data['risk_level'], [s['type'] for s in signals])
        
        # 8. Create Authenticity Report
        report = database.create_authenticity_report(
            upload_id=upload_id,
            user_id=user_id,
            trust_score=trust_data['score'],
            risk_level=trust_data['risk_level'],
            summary=summary
        )
        report_id = report['id']
        
        # 9. Save Granular Detections
        database.save_manipulation_signals(report_id, signals)
        database.save_risk_assessment(report_id, trust_data['breakdown'], 95.0) # Mock model confidence
        
        return {
            "report_id": report_id,
            "trust_score": trust_data['score'],
            "risk_level": trust_data['risk_level'],
            "summary": summary,
            "signals": signals,
            "metadata": metadata,
            "score_breakdown": trust_data['breakdown']
        }
        
    except Exception as e:
        print(f"Error in analysis pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def get_history(email: str = "anonymous@deeptrust.ai"):
    """Fetch complete investigation history for a user."""
    try:
        user = database.get_or_create_user(email)
        history = database.get_full_investigation_history(user['id'])
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
