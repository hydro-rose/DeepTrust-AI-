"""
Trust Score Calculator
Combines predictions from multiple modalities into a single trust score.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TrustScoreInput:
    image_fake_prob: Optional[float] = None
    video_fake_prob: Optional[float] = None
    audio_fake_prob: Optional[float] = None
    metadata_score: Optional[float] = None  # 0.0 = suspicious, 1.0 = clean


# Weights for each modality
WEIGHTS = {
    "image": 0.35,
    "video": 0.40,
    "audio": 0.25,
    "metadata": 0.10  # Bonus modifier
}


def calculate_trust_score(inputs: TrustScoreInput) -> dict:
    """
    Calculate a weighted trust score from multi-modal predictions.
    
    Trust Score = (1 - weighted_avg_fake_prob) * 100
    
    Returns:
        dict with score (0-100), risk_level, breakdown, recommendation
    """
    available = {}
    
    if inputs.image_fake_prob is not None:
        available["image"] = inputs.image_fake_prob
    if inputs.video_fake_prob is not None:
        available["video"] = inputs.video_fake_prob
    if inputs.audio_fake_prob is not None:
        available["audio"] = inputs.audio_fake_prob
    
    if not available:
        return {
            "score": 50,
            "risk_level": "UNKNOWN",
            "breakdown": {},
            "recommendation": "No media analyzed"
        }
    
    # Calculate weighted fake probability
    total_weight = sum(WEIGHTS[k] for k in available)
    weighted_fake = sum(
        WEIGHTS[k] * v for k, v in available.items()
    ) / total_weight
    
    # Metadata modifier (small bonus/penalty)
    if inputs.metadata_score is not None:
        # Metadata suspicion adds up to 10 point penalty
        metadata_penalty = (1 - inputs.metadata_score) * 10
        weighted_fake = min(1.0, weighted_fake + metadata_penalty / 100)
    
    # Trust score (0–100, higher = more trustworthy)
    score = max(0, min(100, round((1 - weighted_fake) * 100)))
    
    # Risk level
    if score >= 75:
        risk_level = "LOW"
        recommendation = "Media appears authentic. No significant deepfake indicators found."
    elif score >= 50:
        risk_level = "MEDIUM"
        recommendation = "Some suspicious signals detected. Manual review recommended."
    elif score >= 25:
        risk_level = "HIGH"
        recommendation = "Strong deepfake indicators. Do not trust without verification."
    else:
        risk_level = "CRITICAL"
        recommendation = "Near-certain synthetic media. Highly likely to be a deepfake."
    
    # Per-modality breakdown
    breakdown = {}
    for modality, fake_prob in available.items():
        breakdown[modality] = {
            "fake_prob": round(fake_prob, 3),
            "contribution": round(WEIGHTS[modality] / total_weight * 100, 1),
            "verdict": "FAKE" if fake_prob > 0.5 else "REAL"
        }
    
    return {
        "score": score,
        "weighted_fake_prob": round(weighted_fake, 3),
        "risk_level": risk_level,
        "breakdown": breakdown,
        "recommendation": recommendation
    }


def format_risk_badge(risk_level: str) -> str:
    """Return colored emoji badge for risk level."""
    badges = {
        "LOW": "🟢 LOW RISK",
        "MEDIUM": "🟡 MEDIUM RISK",
        "HIGH": "🔴 HIGH RISK",
        "CRITICAL": "🚨 CRITICAL",
        "UNKNOWN": "⚪ UNKNOWN"
    }
    return badges.get(risk_level, "⚪ UNKNOWN")
