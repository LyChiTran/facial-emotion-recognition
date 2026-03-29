# 🎮 Hướng Dẫn Chạy Dự Án Local

## 📋 Yêu Cầu Hệ Thống

- **OS**: Windows 10/11, macOS, hoặc Linux
- **Python**: 3.11+ (khác version có thể gặp lỗi)
- **RAM**: Tối thiểu 4GB (khuyến nghị 8GB)
- **Disk**: Ít nhất 2GB cho dependencies
- **GPU** (Optional): NVIDIA GPU hỗ trợ CUDA tăng tốc độ 5-10x

---

## 🚀 Quick Start (5 phút)

### Step 1: Chuẩn bị

```bash
# Mở Terminal/PowerShell
# Đi tới folder dự án
cd "d:/Dự án cá nhân/ad-emotion-analyzer"
```

### Step 2: Tạo Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Kết quả**: Terminal/Prompt sẽ hiển thị `(venv)` ở đầu dòng

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

⏳ Thời gian: 2-5 phút (tùy internet)

### Step 4: Chạy Ứng Dụng

```bash
python main.py
```

📱 **Output**:
```
============================================================
🚀 AD EMOTION ANALYZER - Starting Server
============================================================
📍 Open browser at: http://localhost:7860
⚙️  Device: CPU (change to 'cuda' in code for GPU support)
============================================================
```

### Step 5: Mở Trình Duyệt

Truy cập: **http://localhost:7860**

---

## 🎬 Demo Workflow

### 1. Thử Single Image Analysis (1 phút)

```
Tab: 📸 Single Image Analysis
│
├─ Upload ảnh selfie hoặc ảnh khuôn mặt bất kỳ
├─ Click "🔍 Analyze Image"
└─ Kết quả:
   ├─ 🎯 Ảnh được annotate (vẽ bbox + emotion label)
   ├─ 📊 Biểu đồ cột 7 cảm xúc
   └─ 📝 Chi tiết confidence scores
```

### 2. Thử Video Analysis (3-5 phút)

```
Tab: 🎬 Video Advertisement Analysis
│
├─ Upload video ngắn (.mp4, .avi)
│  └─ Gợi ý: Video 30-60 giây để test nhanh
│
├─ Frame Interval: 0.5 (mặc định, để nguyên)
│
├─ Click "🎯 Analyze Video"
│  └─ ⏳ Chờ processing (tùy dài video)
│
└─ Kết quả:
   ├─ 📊 Timeline Chart (7 dòng cảm xúc theo thời gian)
   ├─ 💭 Dominant Emotion
   ├─ 📈 Positive/Negative/Resonance Scores
   ├─ 🎯 Emotional Peaks (điểm cao nhất)
   ├─ 📥 Download CSV report
   └─ 📄 Export Full Report (.zip)
```

### 3. Thử A/B Testing (5-10 phút)

```
Tab: ⚖️ A/B Testing
│
├─ Upload Video A (quảng cáo version 1)
├─ Upload Video B (quảng cáo version 2)
│
├─ Click "⚔️ Compare Videos"
│  └─ ⏳ Chờ xử lý cả hai video
│
└─ Kết quả:
   ├─ 📊 Biểu đồ so sánh side-by-side
   ├─ 🏆 Winner: Version A hoặc B
   ├─ 📈 Improvement %
   ├─ 💡 Insights (ví dụ: "Version A tích cực hơn 32%")
   └─ 📥 Download CSV comparison
```

### 4. Xem Lịch Sử

```
Tab: 📈 History & Dashboard
│
├─ Click "🔄 Refresh History"
│
└─ Xem:
   ├─ 📋 20 phân tích gần đây
   └─ 📊 Thống kê tổng hợp (Avg Resonance, Common Emotion, etc.)
```

---

## 📁 Tạo Data Test

### Test Image

```bash
# Tạo thư mục test
mkdir test_data

# Copy ảnh selfie vào test_data/
# (hoặc download ảnh từ internet)
```

### Test Video

**Cách 1**: Tạo video test bằng MoviePy

```python
from moviepy.editor import *

# Tạo video 10 giây với text
clip = TextClip("Test Video", fontsize=70, color='white')
clip = clip.set_duration(10)
clip = clip.set_fps(24)
video = ColorClip(size=(640, 480), color=(0, 0, 0)).set_duration(10)
final = CompositeVideoClip([video, clip.set_position('center')])
final.write_videofile("test_video.mp4", verbose=False, logger=None)
```

**Cách 2**: Sử dụng video có sẵn
- Tìm video quảng cáo trên YouTube
- Download bằng `yt-dlp` hoặc `ffmpeg`
- Cắt ngắn thành 10-30 giây

---

## ⚡ Performance Tips

### 🖥️ Mode: CPU (Mặc định)
- ✅ Tương thích toàn bộ máy
- ❌ Chậm (10-30 phút cho video 5 phút)
- 💾 RAM ít hơn

### 🎮 Mode: GPU (NVIDIA)
- ✅ Nhanh gấp 5-10x
- ❌ Cần NVIDIA GPU + CUDA
- 💾 RAM nhiều hơn

**Bật GPU:**

1. Cài CUDA Toolkit: https://developer.nvidia.com/cuda-toolkit
2. Cài cuDNN: https://developer.nvidia.com/cudnn
3. Update PyTorch:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```
4. Edit `main.py`:
```python
emotion_detector = EmotionDetector(device='cuda')  # Change 'cpu' to 'cuda'
```

### 📊 Tối ưu Frame Processing

| Frame Interval | Quality | Speed |
|---|---|---|
| 0.1s | Rất chi tiết | Rất chậm |
| 0.5s | Tốt | Bình thường |
| 1.0s | Khá | Nhanh |
| 2.0s | Thô | Rất nhanh |

**Khuyến nghị**: 0.5s cho cân bằng giữa chất lượng và tốc độ

---

## 🔧 Troubleshooting

### ❌ Lỗi: ModuleNotFoundError

```bash
# Kiểm tra virtual env đã activate chưa
# (Cần thấy (venv) ở đầu terminal)

# Nếu chưa, activate lại:
# Windows:
.\venv\Scripts\activate.ps1

# macOS/Linux:
source venv/bin/activate

# Then reinstall:
pip install -r requirements.txt
```

### ❌ Lỗi: No module named 'mediapipe'

```bash
# Cài riêng
pip install mediapipe==0.10.8

# Hoặc upgrade
pip install --upgrade mediapipe
```

### ❌ Lỗi: CUDA out of memory (GPU)

**Giải pháp:**
- Chuyển sang CPU mode
- Giảm batch size
- Giảm độ dài video
- Tăng frame interval

```python
# Trong main.py
emotion_detector = EmotionDetector(device='cpu')  # Fallback to CPU
```

### ❌ Gradio không mở được

```bash
# Kiểm tra port 7860 có bị chiếm không
# Nếu bị chiếm, chỉnh port trong main.py:
demo.launch(server_port=7861)  # Use port 7861 instead

# Hoặc kill tiến trình chiếm port
# Windows:
netstat -ano | findstr :7860
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:7860 | xargs kill -9
```

### ❌ Video processing quá chậm

```python
# Trong main.py, tăng frame interval
frame_interval = 1.0  # Thay vì 0.5

# Hoặc giảm độ phân giải video trước khi upload
# ffmpeg -i input.mp4 -s 640x480 output.mp4
```

### ❌ WeasyPrint lỗi (PDF export không hoạt động)

```bash
# Windows (Chocolatey)
choco install weasyprint

# hoặc:
pip install weasyprint==60.1

# macOS
brew install weasyprint

# Linux (Ubuntu/Debian)
sudo apt-get install weasyprint
```

---

## 💾 Export & Dataflow

```
Video Upload
    │
    ├─→ Validate (format, duration)
    │
    ├─→ Extract Frames
    │   └─→ MediaPipe Face Detection
    │       └─→ YOLOv8 Emotion Classification
    │           └─→ Collect Timeline Data
    │
    ├─→ Calculate Metrics
    │   ├─ Dominant Emotion
    │   ├─ Positive/Negative Scores
    │   ├─ Emotional Resonance
    │   └─ Emotional Peaks
    │
    ├─→ Save to Database (SQLite)
    │   └─ anonymized, no original images
    │
    ├─→ Generate Visualizations
    │   ├─ Timeline Chart (Plotly)
    │   ├─ Emotion Distribution
    │   └─ Gauge Charts
    │
    └─→ Export Reports
        ├─ CSV (Detailed frames)
        ├─ CSV (Summary metrics)
        ├─ CSV (Emotion scores)
        ├─ CSV (Peaks)
        ├─ PDF (Professional report)
        └─ ZIP (All files)
```

---

## 🎓 Learning Resources

### Hiểu về Emotion Detection

- [MediaPipe Face Detection](https://developers.google.com/mediapipe/solutions/vision/face_detector)
- [YOLOv8 Classification](https://docs.ultralytics.com/tasks/classify/)
- [Emotion Recognition in AI](https://en.wikipedia.org/wiki/Emotion_recognition)

### Video Processing

- [OpenCV Tutorial](https://opencv.org/university/)
- [MoviePy Documentation](https://zulko.github.io/moviepy/)

### Gradio Interface

- [Gradio Official Docs](https://gradio.app/guides/)
- [Gradio Source Code](https://github.com/gradio-app/gradio)

---

## 🛠️ Advanced Configuration

### Custom Model Path

```python
# main.py, line ~30
emotion_detector = EmotionDetector(
    device='cpu',
    model_path='models/custom_emotion_model.pt'  # Your model path
)
```

### Tuning Hyperparameters

```python
# app/core/video_processor.py
# Adjust confidence thresholds, frame intervals, etc.

# app/models/emotion_model.py
# Adjust face detection confidence
self.face_detector = self.mp_face_detection.FaceDetection(
    model_selection=1,
    min_detection_confidence=0.5  # Adjust here
)
```

### Custom Database

```python
# main.py
from app.utils.visualization import DatabaseManager

db_manager = DatabaseManager(db_path='custom/path/database.db')
```

---

## 📝 Sample Output

### CSV Report

```
Frame ID,Timestamp (s),Emotion,Faces Detected,Angry Score,Disgust Score,Fear Score,Happy Score,Sad Score,Surprise Score,Neutral Score
0,0.0,Happy,1,0.0023,0.0012,0.0045,0.9234,0.0034,0.0512,0.0140
1,0.5,Happy,1,0.0015,0.0008,0.0032,0.9123,0.0028,0.0634,0.0160
2,1.0,Surprise,1,0.0008,0.0005,0.0021,0.4234,0.0015,0.5612,0.0105
```

### JSON Analysis Result (for programmatic access)

```json
{
  "video_path": "path/to/video.mp4",
  "duration_seconds": 10.5,
  "total_frames_analyzed": 21,
  "metrics": {
    "dominant_emotion": "Happy",
    "positive_score": 78.5,
    "negative_score": 15.3,
    "emotional_resonance": 72.4,
    "emotional_peak_moments": [
      {
        "timestamp": 2.5,
        "emotion": "Happy",
        "intensity": 0.9234
      }
    ]
  }
}
```

---

## 🆘 Need Help?

### Common Issues Checklist

- [ ] Python 3.11+ installed?
- [ ] Virtual environment activated (see (venv) in terminal)?
- [ ] requirements.txt installed? (`pip list | grep gradio`)
- [ ] Port 7860 available?
- [ ] Video format supported (.mp4, .avi, .mov)?
- [ ] Video duration < 5 minutes?
- [ ] Enough RAM/disk space?

### Debug Mode

```bash
# Run with verbose output
python -c "import sys; print(sys.version)"

# Check installed packages
pip list

# Test imports
python -c "import gradio, cv2, mediapipe; print('✓ All imports OK')"
```

---

**Happy Analyzing! 🚀**
