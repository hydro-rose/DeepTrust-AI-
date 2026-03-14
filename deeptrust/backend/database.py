import os
from supabase import create_client, Client
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialize Supabase client
def get_supabase() -> Client:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase credentials missing from .env")
    return create_client(SUPABASE_URL, SUPABASE_KEY)

# --- USER OPERATIONS ---

def get_or_create_user(email: str):
    supabase = get_supabase()
    resp = supabase.table("users").select("*").eq("email", email).execute()
    
    if resp.data:
        supabase.table("users").update({"last_login": datetime.now().isoformat()}).eq("email", email).execute()
        return resp.data[0]
    else:
        resp = supabase.table("users").insert({"email": email}).execute()
        return resp.data[0]

# --- INVESTIGATION & REPORTING ---

def create_media_upload(user_id, file_name, file_type, file_size, file_hash):
    supabase = get_supabase()
    payload = {
        "user_id": user_id,
        "file_name": file_name,
        "file_type": file_type,
        "file_size": file_size,
        "file_hash": file_hash
    }
    resp = supabase.table("media_uploads").insert(payload).execute()
    return resp.data[0]

def create_authenticity_report(upload_id, user_id, trust_score, risk_level, summary):
    supabase = get_supabase()
    payload = {
        "upload_id": upload_id,
        "user_id": user_id,
        "trust_score": trust_score,
        "risk_level": risk_level,
        "summary": summary
    }
    resp = supabase.table("authenticity_reports").insert(payload).execute()
    return resp.data[0]

def save_manipulation_signals(report_id, signals):
    if not signals: return
    supabase = get_supabase()
    payload = []
    for s in signals:
        payload.append({
            "report_id": report_id,
            "signal_type": s['type'],
            "severity": s['severity'],
            "description": s['desc'],
            "confidence": s['confidence']
        })
    supabase.table("manipulation_signals").insert(payload).execute()

def save_provenance_history(upload_id, metadata):
    supabase = get_supabase()
    payload = {
        "upload_id": upload_id,
        "exif_data": metadata,
        "capture_device": metadata.get('capture_device', 'Unknown'),
        "provenance_strength": metadata.get('provenance_strength', 50)
    }
    supabase.table("provenance_history").insert(payload).execute()

def save_risk_assessment(report_id, breakdown, confidence):
    supabase = get_supabase()
    payload = {
        "report_id": report_id,
        "metadata_integrity_score": breakdown.get('metadata_integrity'),
        "artifact_detection_score": breakdown.get('artifact_detection'),
        "temporal_consistency_score": breakdown.get('consistency'),
        "overall_confidence": confidence
    }
    supabase.table("risk_assessments").insert(payload).execute()

def get_full_investigation_history(user_id, limit=20):
    """Fetch complete report history including signals and assessments for a user."""
    supabase = get_supabase()
    # Complex join using Supabase's Select
    resp = supabase.table("authenticity_reports").select(
        "*, media_uploads(*), manipulation_signals(*), risk_assessments(*)"
    ).eq("user_id", user_id).order("created_at", desc=True).limit(limit).execute()
    return resp.data