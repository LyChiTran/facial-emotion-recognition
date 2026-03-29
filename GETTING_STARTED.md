# 🚀 Getting Started - 5 Minutes

Hướng dẫn này sẽ giúp bạn chạy Ad Emotion Analyzer trong **5 phút**.

---

## 📋 Yêu Cầu Tối Thiểu

- Python 3.11+ ([Download](https://www.python.org/downloads/))
- Máy tính với ≥4GB RAM
- Kết nối internet (để download dependencies)

**Kiểm tra Python:**
```bash
python --version
```

Kết quả phải là `Python 3.11.x` hoặc cao hơn.

---

## 1️⃣ Clone/Download Dự Án (1 phút)

### Option A: Git Clone
```bash
git clone <your-repo-url>
cd ad-emotion-analyzer
```

### Option B: Manual Download
1. Download ZIP từ GitHub/source
2. Extract vào thư mục
3. Mở Terminal/PowerShell ở thư mục đó

```bash
cd /path/to/ad-emotion-analyzer
```

---

## 2️⃣ Tạo Virtual Environment (30s)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

✓ **Kiểm tra**: Terminal sẽ hiển thị `(venv)` ở đầu dòng.

---

## 3️⃣ Install Dependencies (2-3 phút)

```bash
pip install -r requirements.txt
```

Chờ cho đến khi hoàn tất (có thể mất 2-3 phút tùy thuộc vào tốc độ internet).

---

## 4️⃣ Chạy Ứng Dụng (30s)

```bash
python main.py
```

Chờ đến khi thấy thông báo:
```
📍 Open browser at: http://localhost:7860
```

---

## 5️⃣ Mở Trình Duyệt (1 phút)

Truy cập: **http://localhost:7860**

✓ Bạn sẽ thấy giao diện Gradio với 5 tabs.

---

## 🎮 Thử Ngay

### Test 1: Phân tích ảnh từ webcam
1. Chuyển sang tab **📸 Single Image Analysis**
2. Bấm "Webcam" (nếu có) hoặc "Upload Image"
3. Chụp/upload ảnh khuôn mặt
4. Click **"🔍 Analyze Image"**
5. Xem kết quả + biểu đồ cảm xúc

### Test 2: Xem lịch sử
1. Chuyển sang tab **📈 History & Dashboard**
2. Click **"🔄 Refresh History"**
3. Xem phân tích vừa rồi trong lịch sử

---

## ⚡ Tùy Chọn Tiếp Theo

### Phân tích video (≥ 3 phút thêm)
1. **📬 Video Advertisement Analysis** tab
2. Upload file video .mp4 (<= 5 phút)
3. Click **"🎯 Analyze Video"**
4. Xem timeline + metrics
5. Download CSV report

### So sánh A/B (≥ 5 phút)
1. **⚖️ A/B Testing** tab
2. Upload Video A
3. Upload Video B
4. Click **"⚔️ Compare Videos"**
5. Xem winner + insights

---

## ❌ Gặp Lỗi?

### ❌ ModuleNotFoundError
```bash
# Kiểm tra venv đã activate
# Windows: .\venv\Scripts\activate.ps1
# Mac/Linux: source venv/bin/activate

# Re-install
pip install -r requirements.txt
```

### ❌ Port 7860 in use
```bash
# Chọn port khác trong main.py:
# demo.launch(server_port=7861)
```

### ❌ Out of memory
- Giảm frame interval từ 0.5 → 1.0
- Sử dụng video ngắn hơn
- Đóng các ứng dụng khác

### ❌ Thiếu ảnh/video?
Tạo test images:
```bash
mkdir test_data
# Copy ảnh vào test_data/
```

---

## 📚 Tiếp Theo

Khi đã quen:

1. **Đọc [README.md](README.md)** - Hiểu chi tiết tính năng
2. **Đọc [QUICKSTART.md](QUICKSTART.md)** - Tips nâng cao
3. **Xem [examples.py](examples.py)** - Sử dụng API
4. **Deploy lên cloud** - Theo [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 🎯 Các Chức Năng Chính

| Feature | Implementation |
|---------|---|
| 😊 Phân tích cảm xúc ảnh | YOLOv8 + MediaPipe |
| 🎬 Phân tích video | Frame-by-frame processing |
| ⚖️ So sánh A/B | Auto-generated insights |
| 📊 Biểu đồ | Plotly interactive charts |
| 💾 Lưu trữ | SQLite database |
| 📥 Export | CSV + PDF + ZIP formats |
| 📱 Giao diện | Gradio web interface |

---

## 🔧 Tệp Quan Trọng

| File | Mô tả |
|------|-------|
| `main.py` | Giao diện chính |
| `app/models/emotion_model.py` | AI detector |
| `app/core/video_processor.py` | Xử lý video |
| `config.py` | Cấu hình |
| `requirements.txt` | Dependencies |

---

## 💡 Tips

- 💾 **Lưu reports**: Export CSV/PDF từ giao diện
- ⚡ **Nhanh hơn**: Dùng GPU (nếu có NVIDIA)
- 📊 **Analytics**: Xem History tab sau mỗi analysis
- 🎯 **Best practice**: Video 30-60 giây cho test nhanh

---

## 🎓 Học Thêm

```bash
# Xem system status
python test.py

# Chạy API examples
python examples.py

# Xem logs
cat logs/app.log  # Mac/Linux
type logs\app.log  # Windows
```

---

## 🛑 Stop Ứng Dụng

Nhấn **Ctrl+C** trong terminal.

---

## 🚀 Sẵn Sàng?

```bash
# Activate environment
source venv/bin/activate  # Mac/Linux
.\venv\Scripts\activate  # Windows

# Start app
python main.py

# Open browser
# http://localhost:7860
```

---

## ✅ Checklist

- [ ] Python 3.11+ installed
- [ ] Venv created & activated
- [ ] Dependencies installed (`pip list | grep gradio`)
- [ ] App running (`python main.py`)
- [ ] Browser opening to http://localhost:7860
- [ ] 5 tabs visible
- [ ] Can upload image/video
- [ ] Getting results

✨ **Xong! Bắt đầu phân tích cảm xúc của bạn ngay!**

---

## 📞 Help

- 📖 **README.md** - Complete documentation
- ⚡ **QUICKSTART.md** - Detailed guide
- 🏗️ **ARCHITECTURE.md** - Technical details
- 🚀 **DEPLOYMENT.md** - Deploy to cloud
- 🧪 **test.py** - System check

---

**Happy analyzing! 🎉**

Last Updated: March 29, 2024
