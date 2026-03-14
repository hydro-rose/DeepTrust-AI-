import random
import time
import hashlib
import json

def get_file_seed(file_name, file_size):
    """Generate a consistent seed from filename and size."""
    h = hashlib.md5(file_name.encode()).hexdigest()
    return int(h, 16) ^ file_size

class DeepTrustAnalyzer:
    @staticmethod
    def extract_metadata(file_name, file_size, media_type):
        """Simulate metadata extraction (EXIF, Encoding, etc.)"""
        seed = get_file_seed(file_name, file_size)
        rng = random.Random(seed)
        
        is_missing = rng.random() > 0.8
        
        if media_type == 'image':
            return {
                "exif_present": not is_missing,
                "capture_device": rng.choice(["iPhone 14 Pro", "Sony A7 IV", "Unknown"]) if not is_missing else "Unknown",
                "software": rng.choice(["Original Firmware", "Adobe Photoshop 2024", "Unknown"]) if is_missing else "Camera Embedded",
                "compression": "JPEG (Quality 95)" if not is_missing else "Optimized for Web",
                "provenance_strength": 90 if not is_missing else 20
            }
        elif media_type == 'video':
            return {
                "container": "MP4",
                "codec": "H.264",
                "bitrate": "15 Mbps",
                "encoding_signature": "FFmpeg-v6" if is_missing else "Native-AVFoundation",
                "provenance_strength": 85 if not is_missing else 30
            }
        else: # audio
            return {
                "format": "MP3",
                "sample_rate": "44.1 kHz",
                "bit_depth": "16-bit",
                "encoding_signature": "LAME-3.100" if is_missing else "Hardware-Encoder",
                "provenance_strength": 80 if not is_missing else 25
            }

    @staticmethod
    def analyze_image_signals(file_name, file_size):
        """Image analysis returning granular signals."""
        time.sleep(1.2)
        seed = get_file_seed(file_name, file_size)
        rng = random.Random(seed)
        
        signals = []
        is_fake = rng.random() > 0.48
        
        potential_signals = [
            {"type": "GAN_ARTIFACT", "desc": "Subtle checkerboard patterns detected in high-frequency bands"},
            {"type": "FACIAL_GEOMETRY", "desc": "Biometric proportions deviate from natural human constants"},
            {"type": "LIGHTING_INCONSISTENCY", "desc": "Shadow direction in pupil reflection is offset by 14 degrees"},
            {"type": "BOUNDARY_BLEND", "desc": "Inpainting artifacts found at forehead/hairline intersection"}
        ]
        
        if is_fake:
            # Pick 2-3 negative signals
            for s in rng.sample(potential_signals, rng.randint(2, 3)):
                signals.append({**s, "severity": round(rng.uniform(0.6, 0.95), 2), "confidence": round(rng.uniform(70, 95), 1)})
        else:
            # Maybe one minor false positive or just clean
            if rng.random() > 0.8:
                signals.append({**rng.choice(potential_signals), "severity": 0.2, "confidence": 40})
        
        return signals, is_fake

    @staticmethod
    def analyze_video_signals(file_name, file_size):
        """Video analysis returning granular signals."""
        time.sleep(2.0)
        seed = get_file_seed(file_name, file_size)
        rng = random.Random(seed)
        
        signals = []
        is_fake = rng.random() > 0.45
        
        potential_signals = [
            {"type": "TEMPORAL_FLICKER", "desc": "Inter-frame luminance instability detected in face region"},
            {"type": "MOTION_ANOMALY", "desc": "Optical flow vectors exhibit non-physical acceleration"},
            {"type": "IDENTITY_DRIFT", "desc": "Subject biometric hash fluctuates across frame sequence"},
            {"type": "COMPRESSION_GHOSTING", "desc": "Localized re-encoding artifacts around identity-rich zones"}
        ]
        
        if is_fake:
            for s in rng.sample(potential_signals, rng.randint(2, 3)):
                signals.append({**s, "severity": round(rng.uniform(0.7, 0.98), 2), "confidence": round(rng.uniform(75, 99), 1)})
        
        return signals, is_fake

    @staticmethod
    def analyze_audio_signals(file_name, file_size):
        """Audio analysis returning granular signals."""
        time.sleep(1.5)
        seed = get_file_seed(file_name, file_size)
        rng = random.Random(seed)
        
        signals = []
        is_fake = rng.random() > 0.46
        
        potential_signals = [
            {"type": "SPECTRAL_VOCODER", "desc": "Harmonic-to-noise ratio matches neural vocoder signatures"},
            {"type": "PROSODY_MECHANICAL", "desc": "Monotonically regular intonation curve lacking emotional micro-jitter"},
            {"type": "BREATH_MISSING", "desc": "Absence of natural aerodynamic noise in sentence pauses"},
            {"type": "PHONEME_STITCHING", "desc": "Phase discontinuity found at b-v phoneme transitions"}
        ]
        
        if is_fake:
            for s in rng.sample(potential_signals, rng.randint(2, 3)):
                signals.append({**s, "severity": round(rng.uniform(0.65, 0.95), 2), "confidence": round(rng.uniform(70, 96), 1)})
        
        return signals, is_fake
