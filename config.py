"""
Configuration file cho Ad Emotion Analyzer
Centralized settings management
"""

import os
from pathlib import Path
from typing import Optional
import logging

# ══════════════════════════════════════════════════════════════
# PATHS
# ══════════════════════════════════════════════════════════════

PROJECT_ROOT = Path(__file__).parent
APP_DIR = PROJECT_ROOT / 'app'
DATA_DIR = PROJECT_ROOT / 'data'
OUTPUT_DIR = PROJECT_ROOT / 'outputs'

# Create directories if not exist
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ══════════════════════════════════════════════════════════════
# MODEL SETTINGS
# ══════════════════════════════════════════════════════════════

DEVICE = os.getenv('DEVICE', 'cpu')  # 'cpu' or 'cuda'
MODEL_PATH = os.getenv('MODEL_PATH', 'D:\\Dự án cá nhân\\best.onnx')

# Emotions
EMOTIONS_LIST = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']

# ══════════════════════════════════════════════════════════════
# VIDEO PROCESSING SETTINGS
# ══════════════════════════════════════════════════════════════

MAX_VIDEO_DURATION = int(os.getenv('MAX_VIDEO_DURATION', '300'))  # 5 minutes
DEFAULT_FRAME_INTERVAL = float(os.getenv('FRAME_INTERVAL', '0.5'))  # seconds

ALLOWED_VIDEO_FORMATS = ('.mp4', '.avi', '.mov', '.flv', '.mkv', '.webm')

# ══════════════════════════════════════════════════════════════
# GRADIO SETTINGS
# ══════════════════════════════════════════════════════════════

GRADIO_SERVER_NAME = os.getenv('GRADIO_SERVER_NAME', '0.0.0.0')
GRADIO_SERVER_PORT = int(os.getenv('GRADIO_SERVER_PORT', '7860'))
GRADIO_SHARE = os.getenv('GRADIO_SHARE', 'False').lower() == 'true'

# ══════════════════════════════════════════════════════════════
# DATABASE SETTINGS
# ══════════════════════════════════════════════════════════════

DB_PATH = os.getenv('DB_PATH', str(DATA_DIR / 'analysis_history.db'))

# ══════════════════════════════════════════════════════════════
# LOGGING SETTINGS
# ══════════════════════════════════════════════════════════════

LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_DIR = PROJECT_ROOT / 'logs'
LOG_DIR.mkdir(exist_ok=True)

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_DIR / 'app.log'),
            logging.StreamHandler()
        ]
    )

setup_logging()
logger = logging.getLogger(__name__)

# ══════════════════════════════════════════════════════════════
# EXPORT SETTINGS
# ══════════════════════════════════════════════════════════════

EXPORT_DIR = Path(os.getenv('OUTPUT_DIR', str(OUTPUT_DIR)))
EXPORT_DIR.mkdir(exist_ok=True)

# ══════════════════════════════════════════════════════════════
# PERFORMANCE SETTINGS
# ══════════════════════════════════════════════════════════════

BATCH_SIZE = int(os.getenv('BATCH_SIZE', '8'))
NUM_WORKERS = int(os.getenv('NUM_WORKERS', '4'))

# ══════════════════════════════════════════════════════════════
# FEATURE FLAGS
# ══════════════════════════════════════════════════════════════

ENABLE_FACE_DETECTION = True
ENABLE_EMOTION_CLASSIFICATION = True
ENABLE_PDF_EXPORT = True
ENABLE_DATABASE_STORAGE = True
ENABLE_VISUALIZATION = True

# ══════════════════════════════════════════════════════════════
# Validation Functions
# ══════════════════════════════════════════════════════════════

def validate_config() -> bool:
    """Validate configuration"""
    errors = []
    
    # Check device
    if DEVICE not in ['cpu', 'cuda']:
        errors.append(f"Invalid DEVICE: {DEVICE}. Must be 'cpu' or 'cuda'")
    
    # Check paths
    if not APP_DIR.exists():
        errors.append(f"APP_DIR does not exist: {APP_DIR}")
    
    # Check video duration
    if MAX_VIDEO_DURATION <= 0:
        errors.append(f"MAX_VIDEO_DURATION must be positive: {MAX_VIDEO_DURATION}")
    
    if errors:
        logger.error("Configuration validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        return False
    
    logger.info("✓ Configuration validation passed")
    return True


def print_config():
    """Print current configuration"""
    print("\n" + "="*60)
    print("🔧 CONFIGURATION")
    print("="*60)
    print(f"Device: {DEVICE}")
    print(f"Max Video Duration: {MAX_VIDEO_DURATION}s")
    print(f"Default Frame Interval: {DEFAULT_FRAME_INTERVAL}s")
    print(f"Gradio Server: {GRADIO_SERVER_NAME}:{GRADIO_SERVER_PORT}")
    print(f"Database: {DB_PATH}")
    print(f"Output Dir: {EXPORT_DIR}")
    print("="*60 + "\n")


if __name__ == '__main__':
    validate_config()
    print_config()
