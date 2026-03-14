"""
Video Deepfake Detector
Strategy: Extract frames → Run image detector on each → Aggregate predictions

OpenCV is used for frame extraction.
"""

import os
import tempfile
import numpy as np
from PIL import Image


def extract_frames(video_path: str, max_frames: int = 30, step: int = None) -> list:
    """
    Extract evenly spaced frames from a video file.
    
    Args:
        video_path: Path to the video file
        max_frames: Maximum number of frames to extract
        step: Frame step (auto-calculated if None)
    
    Returns:
        List of (frame_index, PIL.Image) tuples
    """
    try:
        import cv2
    except ImportError:
        raise ImportError("opencv-python required: pip install opencv-python")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"[Video] {total_frames} frames @ {fps:.1f}fps ({duration:.1f}s)")
    
    if step is None:
        step = max(1, total_frames // max_frames)
    
    frames = []
    idx = 0
    
    while cap.isOpened() and len(frames) < max_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            break
        
        # BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        frames.append((idx, pil_image))
        
        idx += step
    
    cap.release()
    print(f"[Video] Extracted {len(frames)} frames")
    return frames


def analyze_frames(frames: list) -> list:
    """
    Run image deepfake detector on each frame.
    
    Returns:
        List of dicts with per-frame results
    """
    from models.image_detector import load_model
    import torch
    
    model, extractor = load_model()
    results = []
    
    for frame_idx, (orig_idx, pil_image) in enumerate(frames):
        try:
            inputs = extractor(images=pil_image, return_tensors="pt")
            with torch.no_grad():
                outputs = model(**inputs)
                probs = torch.softmax(outputs.logits, dim=-1).squeeze().tolist()
            
            id2label = model.config.id2label
            fake_prob = 0.0
            for i, label in id2label.items():
                if "fake" in label.lower() or "deepfake" in label.lower():
                    fake_prob += probs[i]
            
            results.append({
                "frame_idx": orig_idx,
                "fake_prob": fake_prob,
                "is_fake": fake_prob > 0.5
            })
        
        except Exception as e:
            print(f"[Video] Frame {orig_idx} error: {e}")
    
    return results


def aggregate_frame_results(frame_results: list) -> dict:
    """
    Aggregate per-frame predictions into a single video verdict.
    Uses mean + majority vote.
    """
    if not frame_results:
        return {
            "label": "UNKNOWN",
            "confidence": 0.0,
            "fake_prob": 0.5,
            "frames_analyzed": 0,
            "fake_frames": 0
        }
    
    fake_probs = [r["fake_prob"] for r in frame_results]
    fake_frames = sum(1 for r in frame_results if r["is_fake"])
    
    mean_fake_prob = np.mean(fake_probs)
    
    # Weighted approach: mean prediction
    label = "FAKE" if mean_fake_prob > 0.5 else "REAL"
    confidence = round(max(mean_fake_prob, 1 - mean_fake_prob) * 100, 1)
    
    return {
        "label": label,
        "confidence": confidence,
        "fake_prob": float(mean_fake_prob),
        "frames_analyzed": len(frame_results),
        "fake_frames": fake_frames,
        "frame_results": frame_results
    }


def detect_video(video_path: str, max_frames: int = 30) -> dict:
    """
    Full video deepfake detection pipeline.
    
    Args:
        video_path: Path to video file
        max_frames: Max frames to sample
    
    Returns:
        Detection result dict
    """
    print(f"[Video] Analyzing: {video_path}")
    
    # Step 1: Extract frames
    frames = extract_frames(video_path, max_frames=max_frames)
    
    if not frames:
        return {
            "label": "UNKNOWN",
            "confidence": 0.0,
            "fake_prob": 0.5,
            "frames_analyzed": 0,
            "fake_frames": 0,
            "model": "Frame extraction failed"
        }
    
    # Step 2: Analyze each frame
    frame_results = analyze_frames(frames)
    
    # Step 3: Aggregate
    result = aggregate_frame_results(frame_results)
    result["model"] = "EfficientNet-B4 per-frame (avg aggregation)"
    
    print(f"[Video] Result: {result['label']} ({result['confidence']}%) "
          f"| {result['fake_frames']}/{result['frames_analyzed']} fake frames")
    
    return result
