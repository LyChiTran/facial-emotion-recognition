# ONNX Model Integration Guide

## 📋 Các thay đổi đã thực hiện

Ứng dụng Ad Emotion Analyzer đã được cập nhật để hỗ trợ mô hình ONNX (.onnx). Dưới đây là các thay đổi chính:

### 1. **File cập nhật: `app/models/emotion_model.py`**

#### Thêm import onnxruntime:
```python
try:
    import onnxruntime as ort
    ONNX_AVAILABLE = True
except ImportError:
    ONNX_AVAILABLE = False
```

#### Phương thức mới:
- `_load_yolo_model()` - Load mô hình YOLOv8
- `_load_onnx_model()` - Load mô hình ONNX
- `_onnx_inference()` - Thực hiện inference với ONNX

#### Cập nhật phương thức:
- `_load_model()` - Tự động phát hiện loại model (YOLOv8 hoặc ONNX)
- `classify_emotion()` - Hỗ trợ cả hai loại model

### 2. **File cập nhật: `config.py`**

Đã cập nhật đường dẫn model mặc định:
```python
MODEL_PATH = os.getenv('MODEL_PATH', 'D:\\Dự án cá nhân\\best.onnx')
```

### 3. **File cập nhật: `requirements.txt`**

Thêm dependency:
```
onnxruntime==1.17.1
```

---

## 🚀 Hướng dẫn sử dụng mô hình ONNX của bạn

### Bước 1: Cài đặt onnxruntime

```bash
pip install onnxruntime==1.17.1
```

**Lưu ý GPU:**
- Nếu muốn sử dụng GPU, cài đặt phiên bản GPU:
```bash
pip install onnxruntime-gpu==1.17.1 --index-url https://aiinfra.pkgs.visualstudio.com/PublicPackages/index/simple/
```

### Bước 2: Đảm bảo mô hình ONNX ở đúng vị trí

Mô hình của bạn hiện đang ở:
```
D:\Dự án cá nhân\best.onnx
```

**Hoặc** bạn có thể:
1. Sao chép vào thư mục dự án: `ad-emotion-analyzer/models/best.onnx`
2. Cập nhật `MODEL_PATH` trong `config.py` nếu cần

### Bước 3: (Tùy chọn) Cập nhật MODEL_PATH

**Cách 1: Sửa trong `config.py` (cố định)**
```python
MODEL_PATH = os.getenv('MODEL_PATH', 'đường/dẫn/tới/model.onnx')
```

**Cách 2: Sử dụng environment variable (linh hoạt)**
```bash
# Trên Windows PowerShell
$env:MODEL_PATH = "D:\Dự án cá nhân\best.onnx"
python main.py

# Hoặc trên Windows Command Prompt
set MODEL_PATH=D:\Dự án cá nhân\best.onnx
python main.py

# Hoặc tạo file .env
# Thêm vào file .env.local (hoặc tạo mới):
MODEL_PATH=D:\Dự án cá nhân\best.onnx
```

---

## 🔍 Các tính năng hỗ trợ

### ✅ Hỗ trợ loại mô hình:
- **YOLOv8** (.pt, .pth) - Model classification từ Ultralytics
- **ONNX** (.onnx) - Mô hình ONNX từ bất kỳ framework nào
- **Simulation mode** - Nếu không tìm thấy mô hình (demo)

### ✅ Hỗ trợ thiết bị:
- **CPU** - Sử dụng `CPUExecutionProvider`
- **GPU (CUDA)** - Sử dụng `CUDAExecutionProvider` với fallback to CPU

### ✅ Tự động phát hiện đầu vào mô hình:
- Hỗ trợ cả format **HWC** (Height, Width, Channel) lẫn **CHW** (Channel, Height, Width)
- Tự động chuẩn hóa ảnh về range [0, 1]
- Tự động chuyển đổi từ BGR sang RGB

---

## 🧪 Kiểm tra quá trình setup

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Chạy script kiểm tra
python test.py

# 3. Nếu tất cả pass, chạy ứng dụng
python main.py
```

**Output khi khởi động:**
```
✓ Đang load model ONNX từ: D:\Dự án cá nhân\best.onnx
✓ ONNX model loaded successfully! Providers: ['CUDAExecutionProvider', 'CPUExecutionProvider']
```

---

## 📊 Khắc phục sự cố

### Lỗi: "onnxruntime not found"
**Giải pháp:**
```bash
pip install onnxruntime==1.17.1
```

### Lỗi: "Model not found"
**Kiểm tra:**
1. Đường dẫn trong `MODEL_PATH` có chính xác không?
2. File `best.onnx` có tồn tại tại vị trí đó không?
3. Tên file có phải `.onnx` không?

### Cảnh báo: "Output có X classes, expected 7"
**Giải pháp:**
- Mô hình của bạn được huấn luyện với số lớp khác 7
- Cập nhật `EMOTIONS_LIST` trong `config.py`:
```python
EMOTIONS_LIST = ['class1', 'class2', 'class3', ...]
```
- Hoặc downsample/upsample output của mô hình

### Chậm hoặc lỗi memory
**Giải pháp:**
1. Sử dụng CPU (nếu đang dùng GPU):
```bash
set DEVICE=cpu
python main.py
```
2. Giảm `DEFAULT_FRAME_INTERVAL` trong `config.py`
3. Sử dụng GPU nếu khả dụng:
```bash
pip install onnxruntime-gpu
set DEVICE=cuda
```

---

## 📝 Thông tin mô hình ONNX

### Yêu cầu cho mô hình ONNX của bạn:

1. **Input:**
   - Kích thước: 224×224 pixels (hoặc scale khác)
   - Format: HWC (H, W, C) hoặc CHW (C, H, W) - tự động phát hiện
   - Data type: float32
   - Range: [0, 1] hoặc [0, 255]

2. **Output:**
   - Số lớp: 7 (cho 7 emotions)
   - Format: Probabilities (softmax), shape (1, 7) hoặc (7,)
   - Thứ tự emotions: `['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']`

### Kiểm tra mô hình ONNX:

```python
import onnxruntime as ort

# Load model
session = ort.InferenceSession('best.onnx')

# Xem inputs
print("Inputs:", session.get_inputs()[0].name, session.get_inputs()[0].shape)

# Xem outputs
print("Outputs:", session.get_outputs()[0].name, session.get_outputs()[0].shape)
```

---

## 🎯 Các bước tiếp theo

1. ✅ Cài đặt `onnxruntime`
2. ✅ Xác nhận mô hình ONNX ở vị trí đúng
3. ✅ Chạy `python test.py` để kiểm tra
4. ✅ Chạy `python main.py` để khởi động ứng dụng
5. ✅ Tải ảnh/video lên web UI và kiểm tra kết quả

---

## 💡 Ghi chú

- **Inference speed:** ONNX thường nhanh hơn PyTorch vì đã được tối ưu
- **Model compatibility:** Mô hình ONNX có thể được export từ PyTorch, TensorFlow, v.v.
- **Backup phương thức:** Nếu ONNX load thất bại, ứng dụng sẽ tự động chuyển sang simulation mode

---

**Cần giúp đỡ?** Kiểm tra [README.md](README.md) hoặc [QUICKSTART.md](QUICKSTART.md)
