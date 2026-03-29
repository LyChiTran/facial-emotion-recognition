# ✅ Installation & Setup Checklist

## Pre-Installation Checklist

- [ ] **Python 3.11+ installed**
  ```bash
  python --version  # Should show 3.11.x or higher
  ```

- [ ] **pip/pip3 available**
  ```bash
  pip --version
  ```

- [ ] **Git installed** (for cloning)
  ```bash
  git --version
  ```

- [ ] **At least 4GB RAM available**
  - Check in Task Manager (Windows) or System Monitor (Linux)

- [ ] **At least 2GB free disk space**
  ```bash
  # Windows: Check C: drive properties
  # Linux: df -h
  # macOS: df -h
  ```

---

## Installation Steps Checklist

### ✅ Step 1: Clone/Setup Project

- [ ] Create project folder
  ```bash
  mkdir ad-emotion-analyzer
  cd ad-emotion-analyzer
  ```

- [ ] Copy all files from project into this directory
  - main.py
  - requirements.txt
  - config.py
  - app/ folder with subfolders
  - All documentation files

- [ ] Verify key files exist
  ```bash
  # All these should exist:
  test -f main.py && echo "✓ main.py"
  test -f requirements.txt && echo "✓ requirements.txt"
  test -d app && echo "✓ app folder"
  ```

### ✅ Step 2: Create Virtual Environment

**Windows (PowerShell):**
- [ ] Run: `python -m venv venv`
- [ ] Verify venv created: `test -d venv`
- [ ] Activate: `.\venv\Scripts\Activate.ps1`
- [ ] Check activation: Terminal shows `(venv)` prefix

**Windows (Command Prompt):**
- [ ] Run: `python -m venv venv`
- [ ] Verify venv created: `dir venv`
- [ ] Activate: `venv\Scripts\activate.bat`
- [ ] Check activation: Terminal shows `(venv)` prefix

**macOS/Linux:**
- [ ] Run: `python3 -m venv venv`
- [ ] Verify venv created: `ls venv`
- [ ] Activate: `source venv/bin/activate`
- [ ] Check activation: Terminal shows `(venv)` prefix

### ✅ Step 3: Install Dependencies

- [ ] Ensure (venv) is showing in terminal
- [ ] Run: `pip install -r requirements.txt`
- [ ] Wait for installation to complete (2-5 minutes)
- [ ] Verify key packages:
  ```bash
  pip list | grep -E "gradio|torch|mediapipe|ultralytics|opencv"
  ```

### ✅ Step 4: Verify Installation

- [ ] Run system check:
  ```bash
  python test.py
  ```

- [ ] Expected output: ✅ All checks should pass

- [ ] Key verifications from test.py:
  - [ ] Python 3.11+ ✓
  - [ ] Directory structure ✓
  - [ ] Required files ✓
  - [ ] Critical dependencies ✓
  - [ ] Module imports ✓
  - [ ] Ports available ✓

### ✅ Step 5: Create Data Directories

- [ ] `data/` folder exists (auto-created, but verify)
- [ ] `outputs/` folder exists (auto-created, but verify)
- [ ] `logs/` folder exists (auto-created on first run)

```bash
mkdir -p data outputs logs
```

### ✅ Step 6: Configuration Setup (Optional)

- [ ] Copy .env.example to .env.local:
  ```bash
  cp .env.example .env.local  # macOS/Linux
  copy .env.example .env.local  # Windows
  ```

- [ ] Edit .env.local if needed:
  ```ini
  DEVICE=cpu           # or 'cuda' for GPU
  MAX_VIDEO_DURATION=300
  GRADIO_SERVER_PORT=7860
  ```

---

## Pre-Launch Checklist

- [ ] (venv) is activated in terminal
- [ ] `pip list` shows all required packages
- [ ] test.py ran successfully
- [ ] data/ and outputs/ folders exist
- [ ] Port 7860 is available
  ```bash
  # Windows: netstat -ano | findstr :7860
  # Linux/Mac: lsof -ti:7860
  # Should return nothing if available
  ```

---

## Launch Checklist

- [ ] Run: `python main.py`
- [ ] Wait 10-20 seconds for Gradio to start
- [ ] Look for output:
  ```
  ============================================================
  🚀 AD EMOTION ANALYZER - Starting Server
  ============================================================
  📍 Open browser at: http://localhost:7860
  ⚙️  Device: CPU (change to 'cuda' in code for GPU support)
  ============================================================
  ```

- [ ] Browser automatically opens (or manually open: http://localhost:7860)

- [ ] Verify 5 tabs visible:
  - [ ] 📸 Single Image Analysis
  - [ ] 🎬 Video Advertisement Analysis
  - [ ] ⚖️ A/B Testing
  - [ ] 📈 History & Dashboard
  - [ ] ℹ️ About

---

## First-Time Usage Checklist

### Tab 1: Single Image Analysis
- [ ] Click image upload area
- [ ] Select a test image (.jpg, .png)
- [ ] Click "🔍 Analyze Image"
- [ ] Wait for processing
- [ ] Verify results display:
  - [ ] Annotated image shows detected faces
  - [ ] Analysis text shows emotions
  - [ ] Chart shows emotion distribution

### Tab 2: Video Analysis (Optional - if you have test video)
- [ ] Click video upload area
- [ ] Select a short test video (.mp4, .avi, etc.)
- [ ] Keep default frame interval (0.5s)
- [ ] Click "🎯 Analyze Video"
- [ ] Wait for processing
- [ ] Verify results:
  - [ ] Timeline chart displays
  - [ ] Metrics text shows values
  - [ ] CSV export available

### Tab 4: History & Dashboard
- [ ] Click "🔄 Refresh History"
- [ ] Verify previous analyses show in history
- [ ] Verify statistics display
- [ ] Check database creation:
  ```bash
  ls -la data/analysis_history.db
  ```

---

## Troubleshooting Checklist

### Issue: Python version error
- [ ] Check version: `python --version`
- [ ] If < 3.11, download Python 3.11+
- [ ] Add to PATH if needed
- [ ] Restart terminal after Python installation

### Issue: Module not found error
- [ ] Verify (venv) is activated
- [ ] Run: `pip install -r requirements.txt` again
- [ ] Check installation: `pip list | grep gradio`
- [ ] If still missing, install individually:
  ```bash
  pip install gradio==4.26.0
  pip install torch torchvision
  pip install mediapipe==0.10.8
  ```

### Issue: Port 7860 in use
- [ ] Kill process using port:
  ```bash
  # Windows PowerShell:
  (Get-NetTCPConnection -LocalPort 7860).OwningProcess | ForEach-Object {taskkill /PID $_ /F}
  
  # Linux/Mac:
  lsof -ti:7860 | xargs kill -9
  ```
- [ ] Or change port in main.py: `demo.launch(server_port=7861)`

### Issue: CUDA/GPU errors
- [ ] Fallback to CPU:
  ```python
  # In main.py, line ~30:
  emotion_detector = EmotionDetector(device='cpu')  # Change 'cuda' to 'cpu'
  ```

### Issue: Out of memory
- [ ] Close other applications
- [ ] Increase frame interval (in UI or config)
- [ ] Use CPU instead of GPU
- [ ] Process shorter videos

### Issue: No faces detected in image
- [ ] Try different image with clear faces
- [ ] Ensure face is visible and well-lit
- [ ] Verify image format is supported (.jpg, .png, .bmp)
- [ ] Check file is not corrupted

---

## Post-Installation Checklist

### Documentation
- [ ] Read README.md (10 min)
- [ ] Skim QUICKSTART.md (5 min)
- [ ] Review ARCHITECTURE.md if interested (15 min)

### Testing
- [ ] Run examples.py to test API programmatically:
  ```bash
  python examples.py
  ```

### Optional Setup
- [ ] Set up GPU support if available:
  - [ ] Install NVIDIA drivers
  - [ ] Install CUDA Toolkit
  - [ ] Update PyTorch: `pip install torch --index-url https://download.pytorch.org/whl/cu118`
  - [ ] Change device to 'cuda' in main.py

- [ ] Set up Docker (for deployment):
  ```bash
  docker build -t ad-emotion-analyzer .
  docker run -p 7860:7860 ad-emotion-analyzer
  ```

### Deployment (When Ready)
- [ ] Choose deployment platform (Hugging Face, Render, Railway, etc.)
- [ ] Follow DEPLOYMENT.md steps
- [ ] Test deployed version
- [ ] Share public link

---

## Daily Usage Checklist

Before using the app each day:

- [ ] Activate virtual environment:
  ```bash
  # Windows:
  .\venv\Scripts\activate.ps1
  
  # Mac/Linux:
  source venv/bin/activate
  ```

- [ ] Start application:
  ```bash
  python main.py
  ```

- [ ] Open browser to http://localhost:7860

- [ ] Verify 5 tabs load properly

### After Use
- [ ] Export reports if needed (CSV/PDF/ZIP)
- [ ] Download analysis results
- [ ] Stop server: Press Ctrl+C in terminal
- [ ] Deactivate venv (optional): `deactivate`

---

## System Requirements Verification

Run this checklist on your system:

```bash
# Python version
python --version  # Should be 3.11+
✓ _____________________

# Virtual environment
test -d venv  # Or dir venv on Windows
✓ _____________________

# Gradio installed
pip list | grep gradio
✓ _____________________

# PyTorch installed
python -c "import torch; print(torch.__version__)"
✓ _____________________

# MediaPipe installed
python -c "import mediapipe; print('MediaPipe OK')"
✓ _____________________

# CUDA (if using GPU)
python -c "import torch; print(torch.cuda.is_available())"
✓ _____________________

# Port 7860 available
# Windows: netstat -ano | findstr :7860
# Linux/Mac: lsof -ti:7860
✓ _____________________

# Disk space (at least 2GB free)
df -h  # or check explorer
✓ _____________________

# RAM (at least 4GB free)
# Check Task Manager or top command
✓ _____________________
```

---

## Completion Checklist

Once all above items are checked:

- [ ] ✅ Installation complete
- [ ] ✅ System check passed
- [ ] ✅ First-time usage successful
- [ ] ✅ Documentation reviewed
- [ ] ✅ Ready for production use

🎉 **Congratulations! Ad Emotion Analyzer is ready to use!**

---

## Quick Reference Commands

```bash
# Activate environment
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Start app
python main.py

# System check
python test.py

# Run examples
python examples.py

# Check installation
pip list

# Stop app
Ctrl+C

# Deactivate environment
deactivate

# Access app
http://localhost:7860

# View database
sqlite3 data/analysis_history.db

# View logs
cat logs/app.log
```

---

**Last Updated**: March 29, 2024
**Version**: 1.0.0
