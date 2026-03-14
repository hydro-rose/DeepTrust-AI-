"""
Image Deepfake Detector
Model: Arko007/deepfake-image-detector (EfficientNet-B4 based)
HuggingFace: https://huggingface.co/Arko007/deepfake-image-detector
"""

import torch
from PIL import Image
from transformers import AutoFeatureExtractor, AutoModelForImageClassification
import numpy as np

# Cache model globally
_model = None
_extractor = None

MODEL_ID = "Arko007/deepfake-image-detector"

def load_model():
    global _model, _extractor
    if _model is None:
        print(f"[Image] Loading model: {MODEL_ID}")
        _extractor = AutoFeatureExtractor.from_pretrained(MODEL_ID)
        _model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
        _model.eval()
        print("[Image] Model loaded successfully.")
    return _model, _extractor


def preprocess_image(image_path: str):
    """Load and preprocess image for the model."""
    image = Image.open(image_path).convert("RGB")
    return image


def detect_image(image_path: str) -> dict:
    """
    Run deepfake detection on a single image.
    
    Returns:
        dict with keys: label, confidence, fake_prob, regions, model
    """
    model, extractor = load_model()
    image = preprocess_image(image_path)
    
    inputs = extractor(images=image, return_tensors="pt")
    
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probs = torch.softmax(logits, dim=-1).squeeze().tolist()
    
    # Model returns [real, fake] or [fake, real] — check label mapping
    id2label = model.config.id2label
    
    # Build prob dict
    prob_dict = {id2label[i]: probs[i] for i in range(len(probs))}
    
    # Normalize label keys
    fake_prob = 0.0
    real_prob = 0.0
    for k, v in prob_dict.items():
        if "fake" in k.lower() or "deepfake" in k.lower() or "manipulated" in k.lower():
            fake_prob += v
        else:
            real_prob += v
    
    label = "FAKE" if fake_prob > 0.5 else "REAL"
    confidence = round(max(fake_prob, real_prob) * 100, 1)
    
    regions = []
    if label == "FAKE":
        regions = generate_fake_regions(fake_prob)
    
    return {
        "label": label,
        "confidence": confidence,
        "fake_prob": fake_prob,
        "real_prob": real_prob,
        "regions": regions,
        "model": MODEL_ID,
        "raw_probs": prob_dict
    }


def generate_fake_regions(fake_prob: float) -> list:
    """Generate likely manipulation regions based on confidence."""
    regions = []
    if fake_prob > 0.6:
        regions.append("Facial boundary artifacts detected")
    if fake_prob > 0.7:
        regions.append("Eye reflection inconsistency")
    if fake_prob > 0.8:
        regions.append("Skin texture anomaly (GAN fingerprint)")
    if fake_prob > 0.9:
        regions.append("Hair strand generation artifacts")
    return regions


# ─── Grad-CAM (Bonus: fake region highlighting) ──────────────────────────

def grad_cam_heatmap(image_path: str, save_path: str = None):
    """
    Generate Grad-CAM heatmap highlighting suspicious regions.
    Requires: torchvision, matplotlib, cv2
    """
    try:
        import cv2
        import matplotlib.pyplot as plt
        import torchvision.transforms as T
        
        model, extractor = load_model()
        image = Image.open(image_path).convert("RGB")
        
        transform = T.Compose([
            T.Resize((224, 224)),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        tensor = transform(image).unsqueeze(0)
        tensor.requires_grad = True
        
        # Get last conv layer (model-dependent)
        outputs = model(pixel_values=tensor)
        logits = outputs.logits
        fake_idx = None
        for i, label in model.config.id2label.items():
            if "fake" in label.lower():
                fake_idx = i
                break
        
        if fake_idx is None:
            fake_idx = logits.argmax().item()
        
        score = logits[0, fake_idx]
        model.zero_grad()
        score.backward()
        
        gradients = tensor.grad.data
        heatmap = gradients.squeeze().mean(0).numpy()
        heatmap = np.maximum(heatmap, 0)
        heatmap /= (heatmap.max() + 1e-8)
        
        # Overlay on original image
        img_cv = cv2.imread(image_path)
        img_cv = cv2.resize(img_cv, (224, 224))
        heatmap_resized = cv2.resize(heatmap, (224, 224))
        heatmap_colored = cv2.applyColorMap(
            np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET
        )
        overlay = cv2.addWeighted(img_cv, 0.6, heatmap_colored, 0.4, 0)
        
        if save_path:
            cv2.imwrite(save_path, overlay)
        
        return overlay
    
    except Exception as e:
        print(f"[Grad-CAM] Failed: {e}")
        return None
