class TrustScoreEngine:
    @staticmethod
    def calculate_score(metadata, signals, media_type):
        """
        Calculates a 0-100 Trust Score based on:
        - Metadata Integrity (Provenance)
        - Signal Severity (Artifact Detections)
        - Model Confidence
        """
        
        # 1. Start with metadata provenance (Weight: 25%)
        prov_score = metadata.get('provenance_strength', 50)
        
        # 2. Subtract based on signal severity (Weight: 60%)
        # If signals exist, they indicate manipulation
        signal_penalty = 0
        max_signal_confidence = 0
        
        if signals:
            avg_severity = sum(s['severity'] for s in signals) / len(signals)
            max_signal_confidence = max(s['confidence'] for s in signals)
            # Penalty scales with severity and confidence
            signal_penalty = avg_severity * 80 
        
        # 3. Cross-modal consistency (Weight: 15%)
        # For this prototype, we'll assume consistency unless highly severe signals exist
        consistency_score = 100 - (signal_penalty * 0.2)
        
        # Final weighted calculation
        # If signals are high-confidence and high-severity, the score should plummet
        raw_score = (prov_score * 0.25) + (consistency_score * 0.15) + (100 - signal_penalty) * 0.6
        
        final_score = max(0, min(100, round(raw_score)))
        
        # Determine risk level
        if final_score >= 80:
            risk = "Low Risk"
        elif final_score >= 50:
            risk = "Medium Risk"
        elif final_score >= 25:
            risk = "High Risk"
        else:
            risk = "Critical"
            
        return {
            "score": final_score,
            "risk_level": risk,
            "breakdown": {
                "metadata_integrity": prov_score,
                "artifact_detection": round(100 - signal_penalty),
                "consistency": round(consistency_score)
            }
        }

    @staticmethod
    def generate_summary(risk_level, signal_types):
        """Generate an explainable summary."""
        if risk_level == "Low Risk":
            return "Media exhibits strong provenance signals and no significant artificial artifacts. High probability of being authentic."
        elif risk_level == "Medium Risk":
            return f"Caution advised. Suspicious signals detected ({', '.join(signal_types)}). Metadata may be partially stripped or altered."
        elif risk_level == "High Risk":
            return f"Significant manipulation indicators found: {', '.join(signal_types)}. Media shows characteristics typical of synthetic generation."
        else:
            return "Critical authenticity failure. Multiple high-confidence deepfake signatures detected across the media lifecycle."
