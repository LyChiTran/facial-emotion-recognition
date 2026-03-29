"""
Test script - Kiểm tra cấu trúc, dependencies, và configuration
"""

import sys
import subprocess
from pathlib import Path
import importlib

print("\n" + "="*70)
print("🧪 AD EMOTION ANALYZER - System Check")
print("="*70)

# ══════════════════════════════════════════════════════════════
# 1. Python Version Check
# ══════════════════════════════════════════════════════════════
print("\n1️⃣  Python Version Check")
print(f"   Version: {sys.version}")
py_version = sys.version_info
if py_version.major == 3 and py_version.minor >= 11:
    print("   ✅ Python 3.11+ OK")
else:
    print(f"   ⚠️  Warning: Python {py_version.major}.{py_version.minor} (recommended 3.11+)")

# ══════════════════════════════════════════════════════════════
# 2. Directory Structure Check
# ══════════════════════════════════════════════════════════════
print("\n2️⃣  Directory Structure Check")

required_dirs = [
    'app',
    'app/models',
    'app/core',
    'app/utils',
    'data',
    'outputs'
]

for dir_name in required_dirs:
    dir_path = Path(dir_name)
    if dir_path.exists():
        print(f"   ✅ {dir_name}/")
    else:
        print(f"   ❌ {dir_name}/ (missing)")

# ══════════════════════════════════════════════════════════════
# 3. Required Files Check
# ══════════════════════════════════════════════════════════════
print("\n3️⃣  Required Files Check")

required_files = [
    'main.py',
    'requirements.txt',
    'config.py',
    'Dockerfile',
    'README.md',
    'app/__init__.py',
    'app/models/emotion_model.py',
    'app/core/video_processor.py',
    'app/core/report_generator.py',
    'app/utils/visualization.py'
]

for file_name in required_files:
    file_path = Path(file_name)
    if file_path.exists():
        print(f"   ✅ {file_name}")
    else:
        print(f"   ❌ {file_name} (missing)")

# ══════════════════════════════════════════════════════════════
# 4. Dependencies Check
# ══════════════════════════════════════════════════════════════
print("\n4️⃣  Critical Dependencies Check")

critical_packages = [
    'gradio',
    'opencv-cv2',  # Will check as 'cv2'
    'numpy',
    'mediapipe',
    'torch',
    'torchvision',
    'ultralytics',  # YOLOv8
    'pandas',
    'plotly'
]

# Mapping for import names
import_names = {
    'opencv-cv2': 'cv2',
    'ultralytics': 'ultralytics',
}

for package in critical_packages:
    import_name = import_names.get(package, package)
    try:
        importlib.import_module(import_name)
        print(f"   ✅ {package}")
    except ImportError:
        print(f"   ❌ {package} (not installed)")

# ══════════════════════════════════════════════════════════════
# 5. GPU Check
# ══════════════════════════════════════════════════════════════
print("\n5️⃣  GPU/CUDA Check")

try:
    import torch
    print(f"   PyTorch Version: {torch.__version__}")
    print(f"   CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   GPU Name: {torch.cuda.get_device_name(0)}")
        print(f"   ✅ GPU Support Enabled")
    else:
        print(f"   ℹ️  Running on CPU (no GPU detected)")
except Exception as e:
    print(f"   ⚠️  PyTorch check failed: {e}")

# ══════════════════════════════════════════════════════════════
# 6. Model Files Check
# ══════════════════════════════════════════════════════════════
print("\n6️⃣  Model Files Check")

models_dir = Path('models')
if models_dir.exists():
    model_files = list(models_dir.glob('*.pt'))
    print(f"   Found {len(model_files)} model files:")
    for model in model_files:
        print(f"   ✅ {model.name}")
else:
    print(f"   ℹ️  No models/ directory - using simulated inference")

# ══════════════════════════════════════════════════════════════
# 7. Configuration Check
# ══════════════════════════════════════════════════════════════
print("\n7️⃣  Configuration Check")

try:
    import config
    config.validate_config()
    config.print_config()
    print("   ✅ Configuration loaded successfully")
except Exception as e:
    print(f"   ❌ Configuration error: {e}")

# ══════════════════════════════════════════════════════════════
# 8. Import Test
# ══════════════════════════════════════════════════════════════
print("\n8️⃣  Module Import Test")

modules_to_test = [
    ('app.models.emotion_model', 'EmotionDetector'),
    ('app.core.video_processor', 'VideoProcessor'),
    ('app.core.report_generator', 'ReportGenerator'),
    ('app.utils.visualization', 'VisualizationCreator'),
]

all_imports_ok = True
for module_name, class_name in modules_to_test:
    try:
        module = importlib.import_module(module_name)
        cls = getattr(module, class_name)
        print(f"   ✅ {module_name}.{class_name}")
    except Exception as e:
        print(f"   ❌ {module_name}.{class_name}: {e}")
        all_imports_ok = False

# ══════════════════════════════════════════════════════════════
# 9. Disk Space
# ══════════════════════════════════════════════════════════════
print("\n9️⃣  Disk Space")

import shutil
disk_usage = shutil.disk_usage('.')
total_gb = disk_usage.total / (1024**3)
free_gb = disk_usage.free / (1024**3)
print(f"   Total: {total_gb:.2f} GB")
print(f"   Free: {free_gb:.2f} GB")

if free_gb > 2:
    print(f"   ✅ Sufficient disk space")
else:
    print(f"   ⚠️  Low disk space ({free_gb:.2f} GB free)")

# ══════════════════════════════════════════════════════════════
# 10. Ports Check
# ══════════════════════════════════════════════════════════════
print("\n🔟 Ports Check")

import socket

def is_port_available(port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result != 0

if is_port_available(7860):
    print(f"   ✅ Port 7860 available")
else:
    print(f"   ❌ Port 7860 in use (something already running)")

# ══════════════════════════════════════════════════════════════
# Summary
# ══════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("✅ SYSTEM CHECK COMPLETE")
print("="*70)

if all_imports_ok:
    print("\n✨ All critical checks passed! Ready to run:")
    print("   python main.py")
else:
    print("\n⚠️  Some issues detected. Please fix and retry.")
    print("   Run: pip install -r requirements.txt")

print("\n")
