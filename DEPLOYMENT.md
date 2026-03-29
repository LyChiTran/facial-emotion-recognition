# 🌐 Deployment Guide

Hướng dẫn deploy Ad Emotion Analyzer lên cloud platforms.

---

## 📊 Comparison các Platform

| Platform | Cost | Setup | Performance | Best For |
|----------|------|-------|-------------|----------|
| **Hugging Face Spaces** | Free | 5 min | Good | Demo, testing |
| **Render.com** | Free tier available | 10 min | Great | Production |
| **Railway.app** | Free tier available | 10 min | Great | Startups |
| **Vercel** | Free | Complex | Medium | Not ideal |
| **AWS EC2** | $5-50/mo | 30 min | Excellent | Enterprise |
| **Docker Local** | Free | 10 min | Excellent | Local server |

---

## 🚀 Option 1: Hugging Face Spaces (QUICKEST)

### ✅ Pros
- Completely FREE
- No credit card needed
- 1-click deployment
- Automatic HTTPS

### ❌ Cons
- Limited computational resources
- May be slow for large videos
- Shared infrastructure

### Steps

**1. Create Hugging Face Account**
- Go to: https://huggingface.co/join
- Sign up with email or GitHub

**2. Create Space**
- Go to: https://huggingface.co/spaces
- Click "Create new Space"
- Settings:
  - **Name**: ad-emotion-analyzer
  - **License**: Open RAIL
  - **Space SDK**: Docker ✅ (or Gradio)

**3. Upload Files**

Option A: Using Git
```bash
# Clone the space repo
git clone https://huggingface.co/spaces/YOUR_USERNAME/ad-emotion-analyzer
cd ad-emotion-analyzer

# Copy your files
cp -r /path/to/app .
cp main.py requirements.txt .

# Push to HuggingFace
git add .
git commit -m "Initial commit"
git push
```

Option B: Using Web Interface
- Upload files directly via HuggingFace web interface

**4. Wait for Build**
- HuggingFace automatically builds Docker image
- Takes 5-10 minutes
- Your Space URL: `https://huggingface.co/spaces/YOUR_USERNAME/ad-emotion-analyzer`

**5. Access Your App**
- Click the link when finished
- App is live! 🎉

### Optimization for HuggingFace
```python
# main.py - reduce memory usage
# Use CPU instead of GPU
emotion_detector = EmotionDetector(device='cpu')

# Reduce frame processing
frame_interval = 1.0  # Instead of 0.5
```

---

## 🚀 Option 2: Render.com

### ✅ Pros
- Free tier with 750 hours/month
- Easy GitHub integration
- Auto-deploy on push
- Good performance

### ❌ Cons
- Free tier has limitations
- May spin down after inactivity
- Cold start delay

### Steps

**1. Create Dockerfile**

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 7860

# Run application
CMD ["python", "main.py"]
```

**2. Create .dockerignore**

```
venv/
__pycache__/
*.pyc
.git/
.gitignore
*.db
outputs/
data/
.env
```

**3. Push to GitHub**

```bash
git init
git add .
git commit -m "Add Ad Emotion Analyzer"
git push -u origin main
```

**4. Deploy on Render**

- Go to: https://render.com
- Sign up with GitHub
- Click "New" → "Web Service"
- Connect GitHub repo
- Settings:
  - **Name**: ad-emotion-analyzer
  - **Runtime**: Docker
  - **Region**: Singapore (or nearest)
  - **Branch**: main

**5. Set Environment Variables** (if needed)
```
GRADIO_SERVER_NAME=0.0.0.0
DEVICE=cpu
```

**6. Deploy**
- Click "Create Web Service"
- Wait for build (2-5 min)
- Your app URL: `https://ad-emotion-analyzer-xyz.onrender.com`

### Optimization for Render
```python
# main.py
# Render has limited CPU/memory
emotion_detector = EmotionDetector(device='cpu')
video_processor = VideoProcessor(emotion_detector, max_duration_seconds=180)  # 3 min instead of 5
```

---

## 🚀 Option 3: Railway.app

### ✅ Pros
- Simple deployment
- Free tier: $5 credit/month
- GitHub integration
- Good UX

### ❌ Cons
- Credit expires if not used
- Need to top up for production
- Medium performance

### Steps

**1. Create Railway Account**
- Go to: https://railway.app
- Sign up with GitHub

**2. Create New Project**
- Click "New Project"
- Select "GitHub Repo"
- Authenticate GitHub
- Select your repository

**3. Configure Environment**

Railway will auto-detect if `Dockerfile` exists.

If using Dockerfile:
- Set `PORT=7860` (Railway uses PORT env var)

**4. Update main.py for Railway**

```python
# main.py
import os

port = int(os.getenv('PORT', 7860))

demo.launch(
    server_name='0.0.0.0',
    server_port=port,
    share=False
)
```

**5. Deploy**
- Click "Deploy"
- Wait for build
- Get public URL from Dashboard

### Optimization for Railway
```python
# Use CPU
emotion_detector = EmotionDetector(device='cpu')
# Reduce defaults
MAX_VIDEO_DURATION = 180  # 3 minutes
```

---

## 🐳 Option 4: Docker Local/Private Server

### Why Docker?
- ✅ Reproducible environment
- ✅ Can run on any server
- ✅ Easy scaling
- ✅ Production-ready

### Steps

**1. Create Dockerfile**

(Same as Render option above)

**2. Build Image**

```bash
docker build -t ad-emotion-analyzer:latest .
```

**3. Run Container**

```bash
# Local development
docker run -p 7860:7860 \
  -e DEVICE=cpu \
  ad-emotion-analyzer:latest

# Access at: http://localhost:7860
```

**4. Push to Docker Hub** (Optional)

```bash
# Login
docker login

# Tag image
docker tag ad-emotion-analyzer:latest YOUR_USERNAME/ad-emotion-analyzer:latest

# Push
docker push YOUR_USERNAME/ad-emotion-analyzer:latest
```

**5. Deploy on Server**

```bash
# SSH into your server
ssh user@your-server.com

# Pull image
docker pull YOUR_USERNAME/ad-emotion-analyzer:latest

# Run with GPU support (if available)
docker run -d \
  --gpus all \
  -p 7860:7860 \
  --name ad-emotion \
  -e DEVICE=cuda \
  YOUR_USERNAME/ad-emotion-analyzer:latest
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "7860:7860"
    environment:
      - DEVICE=cpu
      - GRADIO_SERVER_NAME=0.0.0.0
    volumes:
      - ./outputs:/app/outputs
      - ./data:/app/data
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

---

## ☁️ Option 5: AWS EC2

### Setup

**1. Launch EC2 Instance**
- AMI: Ubuntu 22.04
- Instance type: t3.medium (free tier) or t3.large (better)
- Storage: 20GB SSD

**2. Security Group**
- Open ports: 22 (SSH), 7860 (Gradio)

**3. Connect via SSH**

```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

**4. Install Dependencies**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install system deps for OpenCV
sudo apt install libsm6 libxext6 libxrender-dev -y
```

**5. Deploy App**

```bash
# Clone repo
git clone https://github.com/YOUR_USERNAME/ad-emotion-analyzer.git
cd ad-emotion-analyzer

# Create virtual env
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
python main.py
```

**6. Keep Running (Using systemd)**

Create `/etc/systemd/system/ad-emotion.service`:

```ini
[Unit]
Description=Ad Emotion Analyzer
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ad-emotion-analyzer
Environment="PATH=/home/ubuntu/ad-emotion-analyzer/venv/bin"
ExecStart=/home/ubuntu/ad-emotion-analyzer/venv/bin/python main.py

Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ad-emotion
sudo systemctl start ad-emotion

# Check status
sudo systemctl status ad-emotion
```

**7. Domain & SSL (Nginx)**

```bash
# Install Nginx
sudo apt install nginx certbot python3-certbot-nginx -y

# Reverse proxy config (/etc/nginx/sites-available/ad-emotion)
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:7860;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Enable site
sudo ln -s /etc/nginx/sites-available/ad-emotion /etc/nginx/sites-enabled/

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com
```

---

## 📊 Performance Comparison

| Deployment | CPU | RAM | Speed | Video Duration |
|------------|-----|-----|-------|-----------------|
| Hugging Face | 2 CPU | 4GB | Slow | 1-2 min |
| Render Free | 0.5 CPU | 512MB | Very Slow | 30-60s |
| Railway Free | 1 CPU | 1GB | Medium | 1-2 min |
| Docker Local | Your PC | Your PC | Fast | 5 min |
| AWS t3.medium | 1 vCPU | 4GB | Good | 5 min |
| AWS t3.large | 2 vCPU | 8GB | Great | 5 min+ GPU |

---

## 🔄 Auto-Deployment Pipeline

### GitHub Actions (Auto-deploy on push)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Render

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Render
        run: |
          curl https://api.render.com/deploy/srv-YOUR_SERVICE_ID?key=${{ secrets.RENDER_DEPLOY_KEY }}
```

### Recommendations

- **Development**: Hugging Face Spaces (free, fast setup)
- **Staging**: Railway.app (easy, reliable)
- **Production**: AWS EC2 + Docker (scalable, reliable)

---

## 🚨 Deployment Checklist

- [ ] All code pushed to GitHub
- [ ] requirements.txt up to date
- [ ] Dockerfile created and tested locally
- [ ] Environment variables set
- [ ] Port correctly configured
- [ ] Database path accessible
- [ ] Output directory writable
- [ ] GPU settings correct (cuda vs cpu)
- [ ] SSL/HTTPS enabled (for production)
- [ ] Monitoring/logging set up
- [ ] Backups configured

---

## 📝 Post-Deployment

### Monitor Logs
```bash
# Render
render logs

# Railway
railway logs

# AWS EC2
sudo journalctl -u ad-emotion -f

# Docker
docker logs -f ad-emotion
```

### Update App

```bash
# Make changes locally
git add .
git commit -m "Update"
git push

# Auto-redeploys on most platforms
# For Docker on server:
docker pull YOUR_USERNAME/ad-emotion-analyzer:latest
docker stop ad-emotion
docker run -d ... YOUR_USERNAME/ad-emotion-analyzer:latest
```

### Scale Up

- Hugging Face → Railway → AWS
- If traffic grows, upgrade instance type
- Consider load balancer for multiple instances

---

## 💡 Cost Comparison (Monthly)

```
Hugging Face Spaces: $0
Railway Free Tier: $0 (limited)
Render Free Tier: $0 (limited)
AWS t3.medium: ~$10/month
AWS t3.large + GPU: ~$100+/month
```

---

## 🆘 Deployment Issues

### Build timeout
- Reduce image size in Dockerfile
- Use slim base image

### Out of memory
- Reduce video duration limit
- Increase frame interval
- Use CPU instead of GPU

### Slow startup
- Pre-load models on startup
- Use warm-up endpoints

### Database locked
- Use persistent volumes
- Implement connection pooling

---

For detailed platform docs:
- Render: https://render.com/docs
- Railway: https://docs.railway.app
- AWS: https://docs.aws.amazon.com/ec2
- Docker: https://docs.docker.com
