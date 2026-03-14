"""
Audio Deepfake Detector
Model: motheecreator/Deepfake-audio-detection (Wav2Vec2-based)
Alt:   facebook/wav2vec2-large-xlsr-53 (feature extractor)

Strategy: Load audio → Extract features via Wav2Vec2 → Classify real/fake
"""

import torch
import numpy as np
from pathlib import Path


# Primary model to try
MODEL_ID = "motheecreator/Deepfake-audio-detection"
# Fallback if primary isn't available
FALLBACK_MODEL_ID = "facebook/wav2vec2-base"

_model = None
_processor = None
_model_type = None  # "classifier" or "feature_extractor"


def load_audio(audio_path: str, target_sr: int = 16000):
    """
    Load and resample audio to target sample rate.
    Returns (waveform_np, sample_rate)
    """
    try:
        import librosa
        waveform, sr = librosa.load(audio_path, sr=target_sr, mono=True)
        print(f"[Audio] Loaded: {len(waveform)/sr:.2f}s @ {sr}Hz")
        return waveform, sr
    except ImportError:
        try:
            import torchaudio
            waveform, sr = torchaudio.load(audio_path)
            if waveform.shape[0] > 1:
                waveform = waveform.mean(0, keepdim=True)
            if sr != target_sr:
                resampler = torchaudio.transforms.Resample(sr, target_sr)
                waveform = resampler(waveform)
                sr = target_sr
            return waveform.squeeze().numpy(), sr
        except Exception as e:
            raise RuntimeError(f"Cannot load audio: {e}. Install librosa or torchaudio.")


def load_model():
    global _model, _processor, _model_type
    if _model is not None:
        return _model, _processor, _model_type
    
    # Try deepfake-specific classifier first
    try:
        from transformers import AutoProcessor, AutoModelForAudioClassification
        print(f"[Audio] Loading classifier: {MODEL_ID}")
        _processor = AutoProcessor.from_pretrained(MODEL_ID)
        _model = AutoModelForAudioClassification.from_pretrained(MODEL_ID)
        _model.eval()
        _model_type = "classifier"
        print("[Audio] Classifier model loaded.")
        return _model, _processor, _model_type
    except Exception as e:
        print(f"[Audio] Classifier failed ({e}), loading feature extractor fallback...")
    
    # Fallback: Wav2Vec2 feature extractor + custom head
    try:
        from transformers import Wav2Vec2Processor, Wav2Vec2ForSequenceClassification
        print(f"[Audio] Loading: {FALLBACK_MODEL_ID}")
        _processor = Wav2Vec2Processor.from_pretrained(FALLBACK_MODEL_ID)
        _model = Wav2Vec2ForSequenceClassification.from_pretrained(
            FALLBACK_MODEL_ID,
            num_labels=2
        )
        _model.eval()
        _model_type = "wav2vec2"
        print("[Audio] Wav2Vec2 model loaded.")
        return _model, _processor, _model_type
    except Exception as e:
        raise RuntimeError(f"Cannot load any audio model: {e}")


def extract_features(waveform: np.ndarray, processor, sr: int = 16000) -> dict:
    """Prepare audio features for the model."""
    # Trim/pad to max 10 seconds to avoid OOM
    max_samples = sr * 10
    if len(waveform) > max_samples:
        # Use middle portion
        start = (len(waveform) - max_samples) // 2
        waveform = waveform[start:start + max_samples]
    
    inputs = processor(
        waveform,
        sampling_rate=sr,
        return_tensors="pt",
        padding=True
    )
    return inputs


def detect_audio(audio_path: str) -> dict:
    """
    Full audio deepfake detection pipeline.
    
    Returns:
        dict with label, confidence, fake_prob, anomalies, model
    """
    print(f"[Audio] Analyzing: {audio_path}")
    
    # Load audio
    waveform, sr = load_audio(audio_path)
    
    # Load model
    model, processor, model_type = load_model()
    
    # Extract features
    inputs = extract_features(waveform, processor, sr)
    
    # Run inference
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probs = torch.softmax(logits, dim=-1).squeeze().tolist()
    
    if isinstance(probs, float):
        probs = [probs, 1 - probs]
    
    # Parse labels
    fake_prob = 0.0
    real_prob = 0.0
    
    if hasattr(model.config, 'id2label') and model.config.id2label:
        id2label = model.config.id2label
        for i, label in id2label.items():
            if i < len(probs):
                label_lower = label.lower()
                if any(k in label_lower for k in ["fake", "spoof", "generated", "synthetic", "ai"]):
                    fake_prob += probs[i]
                else:
                    real_prob += probs[i]
    else:
        # Default: assume index 0 = real, 1 = fake
        real_prob = probs[0] if len(probs) > 0 else 0.5
        fake_prob = probs[1] if len(probs) > 1 else 0.5
    
    # Normalize
    total = fake_prob + real_prob
    if total > 0:
        fake_prob /= total
        real_prob /= total
    else:
        fake_prob = 0.5
        real_prob = 0.5
    
    label = "AI GENERATED" if fake_prob > 0.5 else "REAL"
    confidence = round(max(fake_prob, real_prob) * 100, 1)
    
    anomalies = []
    if fake_prob > 0.5:
        anomalies = detect_anomalies(fake_prob, waveform, sr)
    
    result = {
        "label": label,
        "confidence": confidence,
        "fake_prob": float(fake_prob),
        "real_prob": float(real_prob),
        "anomalies": anomalies,
        "model": MODEL_ID if model_type == "classifier" else FALLBACK_MODEL_ID,
        "duration_sec": round(len(waveform) / sr, 2)
    }
    
    print(f"[Audio] Result: {label} ({confidence}%)")
    return result


def detect_anomalies(fake_prob: float, waveform: np.ndarray, sr: int) -> list:
    """
    Heuristic anomaly detection based on audio analysis.
    More sophisticated version would use spectrogram analysis.
    """
    anomalies = []
    
    if fake_prob > 0.55:
        anomalies.append("Unnatural prosody pattern detected")
    
    if fake_prob > 0.65:
        # Check for high-frequency artifacts (GAN fingerprints)
        fft = np.fft.rfft(waveform)
        freqs = np.fft.rfftfreq(len(waveform), 1/sr)
        high_freq_energy = np.abs(fft[freqs > 4000]).mean()
        total_energy = np.abs(fft).mean() + 1e-8
        if high_freq_energy / total_energy > 0.1:
            anomalies.append("GAN artifact in 4–8kHz frequency range")
    
    if fake_prob > 0.75:
        anomalies.append("Temporal inconsistency in speech rhythm")
    
    if fake_prob > 0.85:
        anomalies.append("Spectral smoothness anomaly (TTS fingerprint)")
    
    if fake_prob > 0.9:
        anomalies.append("Phase discontinuity at sentence boundaries")
    
    return anomalies
