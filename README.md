# Ad Emotion Analyzer - README

## 🚀 Tổng Quát

**Ad Emotion Analyzer** là công cụ AI chuyên nghiệp giúp marketer phân tích cảm xúc thực tế của khán giả khi xem quảng cáo.

### 🎯 Chức Năng Chính

- **Single Image Analysis**: Phân tích cảm xúc từ ảnh tĩnh
- **Video Advertisement Analysis**: Phân tích toàn bộ video quảng cáo, tính chỉ số cảm xúc
- **A/B Testing**: So sánh hiệu quả cảm xúc giữa hai version video
- **History & Dashboard**: Xem lịch sử phân tích và thống kê

### 💡 Lợi Ích Kinh Doanh

✅ **Tăng ROI quảng cáo** - Xác định creative hiệu quả nhất
✅ **Giảm chi phí sản xuất** - Test giá rẻ trước khi sản xuất quy mô lớn
✅ **Tối ưu creative** - Dựa vào dữ liệu cảm xúc thực tế
✅ **Lợi thế cạnh tranh** - Competitor không có data này

---

## 📋 Tech Stack

```
Language: Python 3.11
├─ Face Detection: MediaPipe
├─ Emotion Classification: YOLOv8
├─ Video Processing: OpenCV + MoviePy
├─ Frontend: Gradio
├─ Visualization: Plotly
├─ Reports: Pandas + WeasyPrint (PDF)
└─ Database: SQLite
```

---

## 🔧 Installation

### 1. Clone hoặc Download Dự Án

```bash
cd ad-emotion-analyzer
```

### 2. Tạo Virtual Environment (Khuyến nghị)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download Model YOLOv8 (Optional)

Nếu bạn muốn sử dụng model YOLOv8 thực tế thay vì simulation:

```bash
# Tạo thư mục models
mkdir -p models

# Download model (hoặc train riêng)
python -c "from ultralytics import YOLO; YOLO('yolov8m-cls.pt')"
```

**Lưu ý**: Ứng dụng hiện sử dụng **inference simulation** cho demo. Để sử dụng model thực:
1. Download hoặc train model YOLOv8 classification cho emotion
2. Cập nhật đường dẫn model trong `main.py`

### 5. Setup Environment (Optional)

```bash
cp .env.example .env.local
# Edit .env.local nếu cần thay đổi settings
```

---

## 🎮 Chạy Ứng Dụng

### Start Gradio Server

```bash
python main.py
```

Ứng dụng sẽ mở ở: **http://localhost:7860**

### GPU Support

Để sử dụng GPU (nhanh hơn 5-10x):

**Bước 1**: Cài CUDA và cuDNN
- [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)
- [cuDNN](https://developer.nvidia.com/cudnn)

**Bước 2**: Cập nhật trong `main.py`:
```python
emotion_detector = EmotionDetector(device='cuda')
```

**Bước 3**: Install PyTorch with CUDA
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## 📱 Sử Dụng

### Tab 1: Single Image Analysis
1. Upload ảnh
2. Ứng dụng tự động detect khuôn mặt
3. Phân loại 7 cảm xúc
4. Xem biểu đồ cảm xúc

**Cảm xúc được hỗ trợ:**
- 😠 Angry (Tức giận)
- 🤢 Disgust (Ghê tởm)
- 😨 Fear (Sợ hãi)
- 😊 Happy (Vui)
- 😢 Sad (Buồn)
- 😮 Surprise (Ngạc nhiên)
- 😐 Neutral (Trung lập)

### Tab 2: Video Analysis
1. Upload video quảng cáo (.mp4, .avi, .mov, v.v.)
2. Chọn frame interval (0.5s mặc định)
3. Chọn "Analyze Video"
4. Xem kết quả:
   - **Timeline Chart**: Cảm xúc theo thời gian
   - **Emotion Metrics**:
     - Dominant Emotion
     - Positive Score = (Happy + Surprise)
     - Negative Score = (Angry + Sad + Disgust + Fear)
     - Emotional Resonance (0-100)
   - **Emotional Peaks**: Các khoảnh khắc gây cảm xúc mạnh
5. Export báo cáo (CSV hoặc PDF)

### Tab 3: A/B Testing
1. Upload Video A và Video B
2. Chọn "Compare Videos"
3. Xem kết quả so sánh:
   - Biểu đồ cạnh nhau
   - Metrics khác nhau
   - Quốc hữu nào tốt hơn
   - Insights tự động
4. Export báo cáo so sánh

### Tab 4: History & Dashboard
- Xem lịch sử 20 phân tích gần đây
- Thống kê: Avg Resonance, Dominant Emotion, v.v.

---

## 📊 Output & Reports

### Định dạng Export

- **CSV Detailed**: Frame-by-frame emotion data
- **CSV Summary**: Metrics tóm tắt
- **CSV Emotion Scores**: Average scores per emotion
- **CSV Peaks**: Emotional peaks
- **ZIP Package**: Tất cả files trên + HTML report
- **PDF**: Professional report (nếu WeasyPrint available)

### Sample Output

```
outputs/
├─ emotion_analysis_20240329_120000.csv
├─ emotion_summary_20240329_120000.csv
├─ emotion_scores_20240329_120000.csv
├─ emotional_peaks_20240329_120000.csv
└─ emotion_report_full_20240329_120000.zip
```

### Sample CSV Content

```
Frame ID,Timestamp (s),Emotion,Faces Detected,Angry Score,Disgust Score,...
0,0.0,Happy,1,0.0023,0.0012,...
1,0.5,Happy,1,0.0015,0.0008,...
2,1.0,Surprise,1,0.0008,0.0005,...
...
```

---

## 🗄️ Database

Ứng dụng sử dụng SQLite để lưu trữ:
- Lịch sử analyses
- Emotional peaks
- A/B comparisons

**File Database**: `data/analysis_history.db`

**Privacy**: 
✅ Không lưu ảnh gốc
✅ Chỉ lưu metadata và emotion scores
✅ Tuân thủ GDPR

---

## 🚀 Deployment

### Option 1: Hugging Face Spaces
```bash
# 1. Tạo GitHub repo với code
# 2. Tạo Space trên HuggingFace
# 3. Connect GitHub repo
# 4. App sẽ tự động deploy
```

### Option 2: Render.com
```bash
# 1. Push code lên GitHub
# 2. Create Web Service trên Render
# 3. Set Start Command: python main.py
# 4. Deploy
```

### Option 3: Railway.app
```bash
# 1. Push code lên GitHub
# 2. Create New Project trên Railway
# 3. Connect GitHub repo
# 4. Auto deploy
```

### Option 4: Docker (Local/Server)

Tạo `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

Build & Run:
```bash
docker build -t ad-emotion-analyzer .
docker run -p 7860:7860 ad-emotion-analyzer
```

---

## 🔍 Troubleshooting

### ❌ ImportError: No module named 'mediapipe'
```bash
pip install mediapipe --upgrade
```

### ❌ ModuleNotFoundError: No module named 'ultralytics'
```bash
pip install ultralytics --upgrade
```

### ❌ CUDA out of memory
- Sử dụng CPU hoặc GPU nhỏ hơn
- Giảm batch size
- Giảm video duration

### ❌ Video processing quá chậm
- Tăng frame_interval (e.g., 1s thay 0.5s)
- Giảm video resolution
- Sử dụng GPU

### ❌ WeasyPrint PDF không hoạt động
```bash
# Windows (Chocolatey)
choco install weasyprint

# macOS (Homebrew)
brew install weasyprint

# Linux (Debian/Ubuntu)
sudo apt-get install weasyprint
```

---

## 📚 Project Structure

```
ad-emotion-analyzer/
├── main.py                       # Gradio interface chính
├── requirements.txt              # Dependencies
├── .env.example                  # Environment template
├── README.md                     # Này file
│
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── emotion_model.py      # YOLOv8 + MediaPipe detector
│   ├── core/
│   │   ├── __init__.py
│   │   ├── video_processor.py    # Video analysis + A/B comparison
│   │   └── report_generator.py   # PDF/CSV export
│   └── utils/
│       ├── __init__.py
│       └── visualization.py      # Plotly charts, DB manager
│
├── data/
│   └── analysis_history.db       # SQLite database
│
└── outputs/
    ├── emotion_analysis_*.csv
    ├── emotion_report_*.pdf
    └── (generated reports)
```

---

## 🔐 Privacy & Security

✅ **Privacy First Approach**:
- Không lưu trữ ảnh gốc của người dùng
- Chỉ lưu metadata và emotion scores
- Phân tích hoàn toàn ẩn danh
- GDPR compliant

✅ **Security**:
- Không có external API calls (offline mode)
- Local database không sync cloud
- User control over data export

---

## 📖 API Documentation

### EmotionDetector

```python
from app.models.emotion_model import EmotionDetector

# Khởi tạo
detector = EmotionDetector(device='cpu', model_path='models/emotion.pt')

# Process ảnh
result = detector.process_image(image_np)
# Returns: {
#     'faces': [...],
#     'total_faces': N,
#     'dominant_emotion': 'Happy',
#     'emotion_scores': {
#         'Happy': 0.85,
#         'Sad': 0.05,
#         ...
#     }
# }

# Draw faces with emotion labels
annotated = detector.draw_faces(image_np, result)
```

### VideoProcessor

```python
from app.core.video_processor import VideoProcessor

processor = VideoProcessor(detector, max_duration_seconds=300)

# Phân tích video
result = processor.analyze_video('path/to/video.mp4', frame_interval=0.5)
# Returns comprehensive analysis with timeline, metrics, peaks

# Validate video trước khi analyze
valid, msg = processor.validate_video('path/to/video.mp4')
```

### ReportGenerator

```python
from app.core.report_generator import ReportGenerator

generator = ReportGenerator(output_dir='outputs')

# Generate nhữngloại report
csv_path = generator.generate_csv_report(analysis_result)
pdf_path = generator.generate_pdf_report(analysis_result)
zip_path = generator.generate_full_report_zip(analysis_result)
```

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork repository
2. Create feature branch
3. Make changes
4. Submit pull request

---

## 📞 Support & Contact

- 📧 Email: support@aademotionanalyzer.com
- 🐛 Report Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

---

## 📄 License

MIT License - Feel free to use and modify

---

## 🙏 Credits

- **MediaPipe**: Google's face detection library
- **YOLOv8**: Ultralytics object detection
- **Gradio**: HuggingFace's UI framework
- **Plotly**: Interactive visualizations
- **OpenCV**: Computer vision library

---

**Version**: 1.0.0
**Last Updated**: March 29, 2024
**Author**: Ad Emotion Analyzer Team
