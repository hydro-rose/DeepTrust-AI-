# models package
from models.image_detector import detect_image
from models.video_detector import detect_video
from models.audio_detector import detect_audio

__all__ = ["detect_image", "detect_video", "detect_audio"]
