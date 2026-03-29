# 🏗️ Architecture & Design

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GRADIO WEB INTERFACE                     │
│  (main.py - Gradio Blocks with 5 tabs)                     │
└────────────┬────────────────────────────────────────────────┘
             │
             ├─────────────────────────────────────────────────┐
             ▼                                                 ▼
    ┌──────────────────────┐                    ┌──────────────────────┐
    │ EMOTION DETECTOR     │                    │ VIDEO PROCESSOR      │
    │ (emotion_model.py)   │                    │ (video_processor.py) │
    ├──────────────────────┤                    ├──────────────────────┤
    │ • Face Detection     │                    │ • Frame Extraction   │
    │   (MediaPipe)        │                    │ • Emotion Timeline   │
    │ • Emotion Classify   │                    │ • Metrics Calculate  │
    │   (YOLOv8)           │                    │ • A/B Comparison     │
    │ • Draw Annotations   │                    │ • Peak Detection     │
    └──────────────────────┘                    └──────────────────────┘
             │                                           │
             │◄──────────────────────────────────────────┤
             │                                           │
             ├─────────────────────────────────────────────┐
             ▼                                             ▼
    ┌──────────────────────┐                    ┌──────────────────────┐
    │ DATABASE MANAGER     │                    │ REPORT GENERATOR     │
    │ (visualization.py)   │                    │ (report_generator.py)│
    ├──────────────────────┤                    ├──────────────────────┤
    │ • Save Analyses      │                    │ • Generate CSV       │
    │ • Save Peaks         │                    │ • Generate PDF       │
    │ • Save Comparisons   │                    │ • Generate ZIP       │
    │ • Query History      │                    │ • HTML Reports       │
    └──────────────────────┘                    └──────────────────────┘
             │                                           │
             ▼                                           ▼
    ┌──────────────────────┐                    ┌──────────────────────┐
    │ SQLite Database      │                    │ Output Files         │
    │ (analysis_history.db)│                    │ (outputs/)           │
    │ • Analyses           │                    │ • *.csv              │
    │ • Peaks              │                    │ • *.pdf              │
    │ • Comparisons        │                    │ • *.zip              │
    └──────────────────────┘                    └──────────────────────┘
```

---

## Directory Structure

```
ad-emotion-analyzer/
│
├── 📄 main.py                      # Gradio interface chính
├── 📄 config.py                    # Centralized configuration
├── 📄 test.py                      # System check script
├── 📄 examples.py                  # API usage examples
│
├── 📂 app/                         # Application package
│   ├── __init__.py
│   │
│   ├── 📂 models/                  # AI Models
│   │   ├── __init__.py
│   │   └── 📄 emotion_model.py     # YOLOv8 + MediaPipe
│   │       ├── EmotionDetector       # Main detector class
│   │       └── BatchEmotionProcessor # Batch processing
│   │
│   ├── 📂 core/                    # Core processing logic
│   │   ├── __init__.py
│   │   ├── 📄 video_processor.py   # Video analysis
│   │   │   ├── VideoProcessor         # Single video analysis
│   │   │   └── VideoComparator        # A/B comparison
│   │   └── 📄 report_generator.py  # Export reports
│   │       ├── ReportGenerator        # CSV/PDF generation
│   │       └── Report formats support
│   │
│   └── 📂 utils/                   # Utilities & helpers
│       ├── __init__.py
│       └── 📄 visualization.py     # Visualization + DB
│           ├── DatabaseManager       # SQLite management
│           ├── VisualizationCreator  # Plotly charts
│           └── AnalysisFilter        # Data filtering
│
├── 📂 data/                        # Data directory
│   └── analysis_history.db         # SQLite database (auto-created)
│
├── 📂 outputs/                     # Generated reports
│   ├── emotion_analysis_*.csv
│   ├── emotion_summary_*.csv
│   ├── emotion_report_*.pdf
│   └── emotion_report_full_*.zip
│
├── 📂 logs/                        # Log files (auto-created)
│   └── app.log
│
├── 📄 requirements.txt             # Python dependencies
├── 📄 Dockerfile                   # Docker configuration
├── 📄 docker-compose.yml           # Docker Compose setup
├── 📄 .env.example                 # Environment template
├── 📄 .gitignore                   # Git ignore rules
│
├── 📚 README.md                    # Main documentation
├── 📚 QUICKSTART.md                # Quick start guide
├── 📚 DEPLOYMENT.md                # Deployment guide
└── 📚 ARCHITECTURE.md              # This file
```

---

## Module Descriptions

### 1. **main.py** - Gradio Interface
- **Purpose**: User-facing web interface
- **Tabs**:
  1. Single Image Analysis
  2. Video Advertisement Analysis
  3. A/B Testing
  4. History & Dashboard
  5. About

- **Key Functions**:
  - `analyze_single_image()` - Image processing
  - `analyze_video_upload()` - Video analysis
  - `analyze_ab_comparison()` - A/B comparison
  - `get_analysis_history()` - Fetch history
  - `create_interface()` - Build Gradio UI

---

### 2. **emotion_model.py** - Model Management
- **EmotionDetector** class:
  ```
  Responsibilities:
  ├─ Load MediaPipe Face Detector
  ├─ Load YOLOv8 Classification model
  ├─ Detect faces in image
  ├─ Classify 7 emotions
  ├─ Draw annotations
  └─ Simulate inference (if no model)
  ```

- **Key Methods**:
  - `detect_faces()` - Face detection using MediaPipe
  - `classify_emotion()` - Emotion classification
  - `process_image()` - Complete pipeline
  - `draw_faces()` - Annotation
  - `_simulate_inference()` - Demo mode

- **BatchEmotionProcessor** class:
  - Batch processing multiple images
  - Optimized for performance

---

### 3. **video_processor.py** - Video Analysis
- **VideoProcessor** class:
  ```
  Processing Pipeline:
  Video → Validate → Extract Frames → Face Detection
       → Emotion Classification → Timeline → Metrics
       → Peaks Detection → Results
  ```

- **Key Methods**:
  - `validate_video()` - Check format, duration
  - `extract_frames()` - Extract frames by interval
  - `analyze_video()` - Full analysis pipeline
  - `_calculate_metrics()` - Compute metrics
  - `_find_emotional_peaks()` - Find highlights

- **Metrics Calculated**:
  - Dominant emotion
  - Positive score (Happy + Surprise)
  - Negative score (Angry + Sad + Disgust + Fear)
  - Emotional resonance (0-100)
  - Emotional peaks

- **VideoComparator** class:
  - Compare two videos
  - Generate insights
  - Calculate differences

---

### 4. **report_generator.py** - Report Export
- **ReportGenerator** class:
  ```
  Export Formats:
  ├─ CSV Detailed (frame-by-frame)
  ├─ CSV Summary (metrics)
  ├─ CSV Emotion Scores (averages)
  ├─ CSV Peaks (emotional peaks)
  ├─ PDF Report (WeasyPrint)
  └─ ZIP Package (all above)
  ```

- **Key Methods**:
  - `generate_csv_report()` - Frame-by-frame data
  - `generate_summary_csv()` - Summary metrics
  - `generate_pdf_report()` - PDF export
  - `generate_full_report_zip()` - Complete package
  - `_generate_html_report()` - HTML template

---

### 5. **visualization.py** - UI & Database
- **DatabaseManager** class:
  ```
  Database Schema:
  ├─ analyses (id, analysis_id, type, metrics)
  ├─ emotional_peaks (analysis_id, timestamp, emotion)
  └─ comparisons (comparison_id, video_a, video_b)
  
  Privacy: ❌ NO original images
           ✅ Only metadata + emotion scores
  ```

- **VisualizationCreator** class:
  ```
  Charts Generated:
  ├─ emotion_bar_chart()      → Plotly Bar
  ├─ timeline_chart()         → Plotly Line (multi-series)
  ├─ comparison_chart()       → Plotly Grouped Bar
  └─ gauge_chart()            → Plotly Gauge
  ```

- **AnalysisFilter** class:
  - Get statistics from analyses
  - Filter and aggregate data

---

## Data Flow

### Single Image Analysis
```
Image Upload
    │
    ▼
MediaPipe Face Detection
    │
    ├─ No faces → Return "No face detected"
    │
    ▼
YOLOv8 Emotion Classification (per face)
    │
    ▼
7 Emotion Probabilities
    │
    ├─ Find dominant emotion (max probability)
    │
    ▼
Annotate Image + Create Chart
    │
    ▼
Display Results
```

### Video Analysis
```
Video Upload
    │
    ├─ Validate (format, duration ≤ 5min)
    │
    ▼
Extract Frames (by interval: 0.5s, 1s, etc.)
    │
    ▼
For Each Frame:
    ├─ Face Detection (MediaPipe)
    ├─ Emotion Classification (YOLOv8)
    └─ Store Timeline Entry
    │
    ▼
Aggregate Timeline → Calculate Metrics
    ├─ Dominant emotion
    ├─ Positive/Negative scores
    ├─ Emotional resonance
    └─ Peaks detection
    │
    ▼
Save to Database + Generate Visualizations
    │
    ▼
Display Results + Export Options
```

### A/B Comparison
```
Video A Upload               Video B Upload
    │                             │
    ├─ Analyze Video A ◀─────────┤
    │                             │
    ▼                             ▼
    Metrics A              Metrics B
    │                             │
    └─────── Compare ─────────────┘
                │
                ▼
        Comparison Metrics:
        ├─ Positive Score Diff
        ├─ Negative Score Diff
        ├─ Resonance Diff
        ├─ Winner (A or B)
        └─ Insights (auto-generated)
                │
                ▼
    Create Comparison Chart + Export Report
```

---

## Emotion Classification Pipeline

```
Input Image (224×224)
    │
    ▼
Face Detection (MediaPipe)
    │
    ├─ Confidence Score
    ├─ Bounding Box
    └─ Face Landmarks
    │
    ▼
Crop Face Region (with padding)
    │
    ▼
YOLOv8 Classification Head
    │
    ▼
7-class Softmax
┌────────────────────────────┐
│ Angry   : 0.023            │
│ Disgust : 0.012            │
│ Fear    : 0.045            │
│ Happy   : 0.912 ◄─ MAX     │
│ Sad     : 0.003            │
│ Surprise: 0.004            │
│ Neutral : 0.001            │
└────────────────────────────┘
    │
    ▼
Output: dominant_emotion = "Happy", confidence = 0.912
```

---

## Configuration Management

```
config.py
├─ DEVICE: 'cpu' or 'cuda'
├─ MAX_VIDEO_DURATION: 300s
├─ FRAME_INTERVAL: 0.5s
├─ GRADIO_SERVER_PORT: 7860
├─ DB_PATH: 'data/analysis_history.db'
├─ OUTPUT_DIR: 'outputs'
└─ Feature Flags
    ├─ ENABLE_PDF_EXPORT
    ├─ ENABLE_DATABASE_STORAGE
    └─ ENABLE_VISUALIZATION

Environment Variables (override defaults):
├─ DEVICE=cuda
├─ MAX_VIDEO_DURATION=300
├─ GRADIO_SERVER_PORT=7860
└─ DB_PATH=/custom/path/db.db
```

---

## Performance Considerations

### Memory Usage
```
Component              Memory (approx)
─────────────────────────────────────
YOLOv8 Model           ~500MB
MediaPipe              ~100MB
Gradio Runtime         ~200MB
Loaded Frame           ~10MB per frame
Database              ~50MB (after 1000 analyses)
─────────────────────────────────────
TOTAL (idle)               ~1GB
```

### Processing Speed
```
Device: CPU (single core)
Video Resolution: 640×480
Frame Interval: 0.5s

30-second video:
├─ Frames extracted: 60
├─ Per-frame time: ~1-2 seconds
├─ Total time: 1-2 minutes

With GPU (NVIDIA RTX 3070):
├─ Per-frame time: ~0.1-0.2 seconds
├─ Total time: 10-15 seconds (10-15x faster)
```

### Scalability Considerations
```
Single Instance Limits:
├─ CPU: 1-5 videos/hour
├─ GPU: 10-50 videos/hour
├─ Concurrent users: 1 (blocking)
└─ Max video length: 5 min

For Production Scaling:
├─ Containerize (Docker)
├─ Load Balancer (Nginx)
├─ Multiple replicas (Kubernetes)
├─ Message Queue (RabbitMQ)
├─ Distributed Database (PostgreSQL)
└─ Caching Layer (Redis)
```

---

## Security & Privacy

### Privacy-First Design
```
❌ What We DON'T Store:
├─ Original images/frames
├─ Video files
├─ User identification data
├─ Personal information
└─ Biometric data

✅ What We STORE:
├─ Analysis metadata (timestamp, duration)
├─ Emotion scores (7 probabilities)
├─ Derived metrics (dominance, peaks)
├─ Anonymous analysis IDs (UUID)
└─ Export reports (CSV, PDF)
```

### Database Security
```
SQLite Database (file-based):
├─ Encrypted at rest: ❌ (can be added)
├─ Encrypted in transit: ❌ (file-based)
├─ Backup: ✅ Regular backups recommended
├─ Access Control: ✅ Local file permissions
└─ Data Retention: Configurable
```

### API Security (Future)
```
If deployed as API:
├─ Authentication: JWT tokens
├─ Rate Limiting: 10 requests/min per user
├─ Input Validation: File type, size checks
├─ Error Handling: No sensitive info in errors
└─ HTTPS/TLS: Required for production
```

---

## Error Handling

### Video Processing Errors
```
validate_video()
├─ Invalid format → Error message
├─ File too large → Reject with size info
├─ Duration > 5min → Reject with duration
├─ Corrupted file → Error with details
└─ Missing file → File not found

analyze_video()
├─ Frame extraction fail → Skip frame
├─ Face detection timeout → Continue
├─ Classification error → Return default emotion
└─ Database write fail → Fallback to CSV
```

### GPU/CUDA Errors
```
CUDA Memory Error:
├─ Fallback to CPU automatically
├─ Reduce batch size
├─ Try again with smaller video
└─ Restart service if persistent

CUDA Driver Error:
├─ Check NVIDIA drivers
├─ pip install --upgrade torch torchvision
└─ Fallback to CPU mode
```

---

## Testing Strategy

```
Unit Tests:
├─ emotion_model.py
│  ├─ test_face_detection()
│  ├─ test_emotion_classification()
│  └─ test_batch_processing()
│
├─ video_processor.py
│  ├─ test_frame_extraction()
│  ├─ test_metrics_calculation()
│  └─ test_ab_comparison()
│
└─ report_generator.py
   ├─ test_csv_export()
   ├─ test_pdf_export()
   └─ test_zip_export()

Integration Tests:
├─ test_full_image_pipeline()
├─ test_full_video_pipeline()
└─ test_database_operations()

Performance Tests:
├─ test_batch_speed()
├─ test_memory_usage()
└─ test_concurrent_requests()
```

---

## Future Enhancements

### Phase 2
- [ ] Real-time webcam analysis
- [ ] Custom model training
- [ ] Multi-face tracking across frames
- [ ] Age/gender classification
- [ ] API REST endpoints
- [ ] User authentication

### Phase 3
- [ ] Real-time streaming (RTMP/HLS)
- [ ] Advanced A/B testing metrics
- [ ] Automatic insight generation (NLP)
- [ ] Integration with ad platforms (Facebook, Google)
- [ ] Mobile app

### Phase 4
- [ ] Edge computing (TensorFlow Lite)
- [ ] Cloud deployment templates
- [ ] Advanced analytics dashboard
- [ ] Team collaboration features
- [ ] Compliance reports (GDPR, etc.)

---

## References

### Libraries Used
- [Gradio](https://gradio.app) - UI Framework
- [MediaPipe](https://mediapipe.dev) - Face Detection
- [YOLOv8](https://docs.ultralytics.com) - Object Detection
- [OpenCV](https://opencv.org) - Image Processing
- [Plotly](https://plotly.com) - Visualization
- [PyTorch](https://pytorch.org) - Deep Learning
- [Pandas](https://pandas.pydata.org) - Data Processing
- [WeasyPrint](https://weasyprint.org) - PDF Generation

### Papers & Research
- [YOLOv8 Research](https://arxiv.org/abs/2005.09677)
- [Emotion Recognition Survey](https://arxiv.org/abs/1901.10670)
- [MediaPipe Solutions](https://ai.google.dev/mediapipe)

---

**Architecture Version**: 1.0
**Last Updated**: March 2024
**Author**: Ad Emotion Analyzer Team
