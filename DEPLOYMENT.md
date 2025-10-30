# Deployment Guide 🚀

Complete guide for deploying your Food Classification API to production.

## Table of Contents
- [Docker Setup](#docker-setup)
- [Local Docker Testing](#local-docker-testing)
- [Cloud Deployment Options](#cloud-deployment-options)
- [Production Considerations](#production-considerations)

---

## Docker Setup

### 1. Build Docker Image

First, make sure your model is trained and saved:

```bash
# Verify model exists
ls -lh models/best_model.pth

# Should show file size around 95-100 MB
```

Build the image:

```bash
# Build the image
docker build -t food-classifier:latest .

# Check image size (should be ~2-3 GB)
docker images food-classifier
```

### 2. Run Container Locally

```bash
# Run the container
docker run -d \
  --name food-classifier \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models:ro \
  food-classifier:latest

# Check if it's running
docker ps

# View logs
docker logs food-classifier

# Follow logs in real-time
docker logs -f food-classifier
```

### 3. Test the Container

```bash
# Health check
curl http://localhost:8000/health

# Make a prediction
curl -X POST "http://localhost:8000/predict" \
  -F "file=@test_pizza.jpg" \
  -F "top_k=3"

# Stop container
docker stop food-classifier

# Remove container
docker rm food-classifier
```

---

## Local Docker Testing

### Using Docker Compose (Recommended)

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

### Quick Docker Commands

```bash
# Build
docker-compose build

# Start in foreground (see logs)
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs api

# Restart service
docker-compose restart api

# Stop and remove
docker-compose down

# Stop and remove with volumes
docker-compose down -v
```

---

## Cloud Deployment Options

### Option 1: AWS Elastic Beanstalk (Easiest)

**Prerequisites:**
```bash
# Install AWS CLI
pip install awscli awsebcli

# Configure AWS credentials
aws configure
```

**Deploy:**

```bash
# Initialize EB application
eb init -p docker food-classifier --region us-east-1

# Create environment and deploy
eb create food-classifier-env

# Deploy updates
eb deploy

# Open in browser
eb open

# View logs
eb logs

# SSH into instance
eb ssh

# Terminate environment (when done)
eb terminate food-classifier-env
```

**Estimated Cost:** $10-30/month (t3.small instance)

---

### Option 2: Google Cloud Run (Serverless)

**Prerequisites:**
```bash
# Install gcloud CLI
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID
```

**Deploy:**

```bash
# Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/food-classifier

# Deploy to Cloud Run
gcloud run deploy food-classifier \
  --image gcr.io/YOUR_PROJECT_ID/food-classifier \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --max-instances 10

# Get URL
gcloud run services describe food-classifier --region us-central1
```

**Estimated Cost:** $0-20/month (pay per request, free tier available)

---

### Option 3: Hugging Face Spaces (Free!)

**Best for:** Demos and portfolios

1. **Create Space:**
   - Go to https://huggingface.co/spaces
   - Click "Create new Space"
   - Choose "Docker" as SDK

2. **Create files in your Space:**

`Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py inference.py ./
COPY models/best_model.pth /app/models/

EXPOSE 7860
ENV GRADIO_SERVER_NAME="0.0.0.0"

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
```

`README.md`:
```markdown
---
title: Food Classifier
emoji: 🍕
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
---

# Food Classification API
Classifies food images into 101 categories using ResNet50.
```

3. **Push to Hugging Face:**
```bash
# Install git-lfs
git lfs install

# Clone your space
git clone https://huggingface.co/spaces/YOUR_USERNAME/food-classifier
cd food-classifier

# Copy files
cp ../app.py ../inference.py ../requirements.txt .
cp -r ../models .

# Track large files with git-lfs
git lfs track "*.pth"

# Commit and push
git add .
git commit -m "Initial commit"
git push
```

Your space will auto-deploy! Access at: `https://YOUR_USERNAME-food-classifier.hf.space`

**Cost:** Free! (with usage limits)

---

### Option 4: Railway (Easy & Fast)

**Prerequisites:**
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login
```

**Deploy:**

```bash
# Initialize project
railway init

# Link to new project
railway link

# Deploy
railway up

# Get URL
railway domain
```

**Estimated Cost:** $5-15/month

---

### Option 5: DigitalOcean App Platform

1. **Via Web Interface:**
   - Go to DigitalOcean App Platform
   - Create new app from GitHub repo
   - Select Dockerfile
   - Configure: 1 GB RAM, 1 vCPU
   - Deploy!

2. **Via CLI:**
```bash
# Install doctl
# https://docs.digitalocean.com/reference/doctl/how-to/install/

# Create app spec file (app.yaml)
# Deploy
doctl apps create --spec app.yaml
```

**Estimated Cost:** $12-25/month

---

### Option 6: Render

1. Go to https://render.com
2. Create new "Web Service"
3. Connect GitHub repo
4. Configure:
   - Environment: Docker
   - Instance: Starter ($7/month) or Free
5. Deploy!

**Estimated Cost:** Free tier available, $7+/month for paid

---

## Production Considerations

### 1. Environment Variables

Create `.env` file:
```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
WORKERS=2

# Model
MODEL_PATH=/app/models/best_model.pth

# Logging
LOG_LEVEL=info

# Security (if needed)
API_KEY=your-secret-key-here
```

Update `docker-compose.yml`:
```yaml
services:
  api:
    env_file:
      - .env
    # or
    environment:
      - API_HOST=${API_HOST}
      - API_PORT=${API_PORT}
```

### 2. Add Authentication (Optional)

Update `app.py`:
```python
from fastapi import Header, HTTPException

API_KEY = os.getenv("API_KEY", "")

async def verify_api_key(x_api_key: str = Header(None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

@app.post("/predict", dependencies=[Depends(verify_api_key)])
async def predict_food(...):
    # existing code
```

### 3. Add Rate Limiting

```bash
# Add to requirements.txt
slowapi==0.1.9
```

Update `app.py`:
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/predict")
@limiter.limit("10/minute")
async def predict_food(request: Request, ...):
    # existing code
```

### 4. Monitoring & Logging

**Add Prometheus metrics:**
```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

@app.on_event("startup")
async def startup():
    Instrumentator().instrument(app).expose(app)
```

**Structured logging:**
```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        return json.dumps(log_data)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger = logging.getLogger()
logger.addHandler(handler)
```

### 5. HTTPS/SSL

**Using Let's Encrypt with Nginx:**

Create `nginx.conf`:
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Add to `docker-compose.yml`:
```yaml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - ./certbot/conf:/etc/letsencrypt
      - ./certbot/www:/var/www/certbot
    depends_on:
      - api
```

### 6. CI/CD Pipeline

**GitHub Actions** (`.github/workflows/deploy.yml`):
```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build Docker image
        run: docker build -t food-classifier .
      
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker tag food-classifier ${{ secrets.DOCKER_USERNAME }}/food-classifier:latest
          docker push ${{ secrets.DOCKER_USERNAME }}/food-classifier:latest
      
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.HOST }}
          username: ${{ secrets.USERNAME }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            docker pull ${{ secrets.DOCKER_USERNAME }}/food-classifier:latest
            docker-compose up -d
```

### 7. Performance Optimization

**Model optimization:**
```python
# Quantization for faster inference
import torch.quantization

model = torch.quantization.quantize_dynamic(
    model, {torch.nn.Linear}, dtype=torch.qint8
)
```

**Caching:**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_prediction(image_hash):
    # Cache predictions for identical images
    pass
```

### 8. Health Monitoring

**Uptime monitoring:**
- UptimeRobot (free)
- Pingdom
- Better Uptime

**APM (Application Performance Monitoring):**
- New Relic
- Datadog
- Sentry (for error tracking)

---

## Deployment Checklist

Before deploying to production:

- [ ] Model trained and saved
- [ ] Docker image builds successfully
- [ ] Container runs locally
- [ ] All tests pass
- [ ] Environment variables configured
- [ ] Rate limiting implemented
- [ ] Logging configured
- [ ] Health checks working
- [ ] HTTPS/SSL configured
- [ ] Monitoring set up
- [ ] Backup strategy defined
- [ ] Documentation updated

---

## Cost Comparison

| Platform | Free Tier | Paid | Best For |
|----------|-----------|------|----------|
| Hugging Face | ✅ Yes | Free | Demos, portfolio |
| Google Cloud Run | ✅ Yes | $0-20/mo | Low traffic, serverless |
| Railway | ❌ No | $5-15/mo | Quick deployment |
| Render | ✅ Yes | $7+/mo | Simple apps |
| AWS EB | ❌ No | $10-30/mo | Enterprise, scalability |
| DigitalOcean | ❌ No | $12-25/mo | Predictable pricing |

---

## Quick Deploy Commands

```bash
# Local testing
docker-compose up -d

# Hugging Face (free)
git push hf main

# Google Cloud Run
gcloud run deploy

# AWS Elastic Beanstalk
eb deploy

# Railway
railway up
```

Choose the platform that best fits your needs and budget! 🚀
