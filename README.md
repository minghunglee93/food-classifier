# Food Classification API 🍕🍔🍣

A production-ready food image classification system using deep learning and FastAPI. Classifies images into 101 different food categories.

## 🎯 Project Overview

This project demonstrates the complete ML engineering workflow:
- **Model Training**: Transfer learning with ResNet50 on Food-101 dataset
- **API Development**: RESTful API with FastAPI
- **Containerization**: Docker for easy deployment
- **Production Features**: Logging, error handling, validation, health checks

## 📁 Project Structure

```
food-classifier/
├── train.py              # Model training script
├── inference.py          # Inference module
├── app.py               # FastAPI application
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
├── models/             # Saved models directory
│   └── best_model.pth
├── food-101/           # Dataset directory
│   ├── train/
│   └── test/
└── README.md
```

## 🚀 Getting Started

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Download Dataset

Download the Food-101 dataset:
```bash
# Download and extract
wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
tar -xzf food-101.tar.gz
```

The dataset contains:
- 101 food categories
- 1,000 images per category
- 101,000 total images
- Train/Test split: 75,750 / 25,250

### 3. Train Model

```bash
python train.py
```

Training details:
- **Architecture**: ResNet50 with transfer learning
- **Training time**: ~2-4 hours on GPU (slower on CPU)
- **Expected accuracy**: 60-75% on validation set
- **Model size**: ~100MB

Tips for faster training:
- Reduce `num_epochs` to 5 for quick testing
- Use smaller subset of data initially
- Enable GPU if available

### 4. Test Inference

```bash
python inference.py models/best_model.pth path/to/food_image.jpg
```

### 5. Run API Locally

```bash
# Start the API server
uvicorn app:app --reload

# Or run directly
python app.py
```

The API will be available at `http://localhost:8000`

### 6. Test the API

```bash
# Health check
curl http://localhost:8000/health

# Get all classes
curl http://localhost:8000/classes

# Make prediction
curl -X POST "http://localhost:8000/predict" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@pizza.jpg" \
  -F "top_k=5"
```

Or visit the interactive docs at `http://localhost:8000/docs`

## 🐳 Docker Deployment

### Build Docker Image

```bash
docker build -t food-classifier .
```

### Run Container

```bash
docker run -p 8000:8000 food-classifier
```

### Docker Compose (Optional)

Create `docker-compose.yml`:
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
    environment:
      - LOG_LEVEL=info
```

Run with: `docker-compose up`

## 📡 API Endpoints

### POST /predict
Classify a single food image

**Request:**
- `file`: Image file (JPG, PNG, WEBP)
- `top_k`: Number of predictions (1-20, default: 5)

**Response:**
```json
{
  "success": true,
  "filename": "pizza.jpg",
  "top_prediction": "pizza",
  "confidence": 0.95,
  "predictions": [
    {"class": "pizza", "confidence": 0.95},
    {"class": "flatbread", "confidence": 0.03},
    ...
  ],
  "timestamp": "2025-10-26T10:30:00"
}
```

### POST /predict_batch
Classify multiple images (max 10)

### GET /health
Health check endpoint

### GET /classes
List all 101 food categories

## ☁️ Cloud Deployment Options

### Option 1: AWS (Recommended for learning)

1. **Elastic Beanstalk** (Easiest):
```bash
eb init -p docker food-classifier
eb create food-classifier-env
eb deploy
```

2. **ECS with Fargate**:
- More scalable but more complex
- Good for production workloads

### Option 2: Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/food-classifier

# Deploy
gcloud run deploy food-classifier \
  --image gcr.io/PROJECT_ID/food-classifier \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Option 3: Hugging Face Spaces

1. Create new Space with Docker SDK
2. Push code to Space repository
3. Automatic deployment!

Most beginner-friendly option.

## 🧪 Testing

Create `test_api.py`:
```python
import requests

# Test prediction
files = {'file': open('test_image.jpg', 'rb')}
response = requests.post(
    'http://localhost:8000/predict',
    files=files,
    params={'top_k': 3}
)
print(response.json())
```

Run tests:
```bash
pytest test_api.py
```

## 📊 Performance Metrics

Track these metrics in production:
- **Latency**: Time per prediction (target: <500ms)
- **Throughput**: Requests per second
- **Accuracy**: Top-1 and Top-5 accuracy
- **Error rate**: Failed predictions
- **Model confidence**: Distribution of confidence scores

## 🔧 Troubleshooting

**Issue**: Model takes too long to load
- Solution: Use smaller model or model quantization

**Issue**: Out of memory during training
- Solution: Reduce batch size, use gradient accumulation

**Issue**: Low accuracy
- Solution: Train for more epochs, use data augmentation, try different model

**Issue**: API slow for first request
- Solution: Warm up model on startup with dummy input

## 🎓 Learning Outcomes

By completing this project, you'll learn:
- ✅ Transfer learning and fine-tuning
- ✅ Data augmentation techniques
- ✅ Building production-ready APIs
- ✅ Docker containerization
- ✅ Model deployment and serving
- ✅ Error handling and validation
- ✅ API documentation with FastAPI
- ✅ Cloud deployment basics

## 🚀 Next Steps & Improvements

Once you have the basic system working, enhance it with:

### Phase 2 Enhancements
1. **Docker & Deployment** ✅
   - Containerize with Docker
   - Deploy to cloud (Hugging Face/GCP/AWS)
   - Set up CI/CD pipeline
   - Add monitoring and logging

2. **Testing** ✅
   - Unit tests for model
   - Integration tests for API
   - Load testing
   - Production smoke tests

3. **Better API Features**
   - Rate limiting
   - API key authentication
   - Request caching
   - Async batch processing

4. **Frontend Interface**
   - Simple Gradio UI
   - React web app
   - Mobile app

### Phase 3: Production Features
1. **MLOps Pipeline**
   - Experiment tracking (MLflow/Weights & Biases)
   - Data versioning (DVC)
   - CI/CD for model updates
   - A/B testing framework

2. **Performance Optimization**
   - Model quantization (INT8)
   - ONNX runtime
   - TensorRT optimization
   - Model distillation

3. **Scalability**
   - Kubernetes deployment
   - Auto-scaling policies
   - Load balancing
   - Model serving with TorchServe/TensorFlow Serving

## 💡 Pro Tips

1. **Start Simple**: Get basic version working first, then iterate
2. **Use GPU**: Training on CPU takes 10-20x longer
3. **Monitor Training**: Use TensorBoard or Weights & Biases
4. **Version Everything**: Models, data, code
5. **Test Thoroughly**: Unit tests, integration tests, load tests
6. **Document Well**: Future you will thank present you

## 📚 Resources

### Datasets
- **Food-101**: http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
- **Food-11**: Smaller, 11 categories (good for testing)
- **Recipe1M**: Recipe and image dataset

### Learning Materials
- FastAPI docs: https://fastapi.tiangolo.com
- PyTorch tutorials: https://pytorch.org/tutorials
- Docker docs: https://docs.docker.com
- MLOps resources: https://ml-ops.org

### Tools
- **Experiment Tracking**: Weights & Biases, MLflow
- **Model Serving**: TorchServe, TensorFlow Serving, BentoML
- **Monitoring**: Prometheus + Grafana
- **CI/CD**: GitHub Actions, GitLab CI

## 🐛 Common Issues & Solutions

### Training Issues
```python
# Out of memory? Reduce batch size
Config.batch_size = 16  # instead of 32

# Model not learning? Check learning rate
Config.learning_rate = 0.0001  # try smaller

# Overfitting? Add regularization
model.fc = nn.Sequential(
    nn.Dropout(0.7),  # increase dropout
    nn.Linear(num_features, Config.num_classes)
)
```

### API Issues
```python
# CORS errors? Already handled in app.py
# Need authentication? Add API key middleware
# Want to limit file size? Already implemented
# Need rate limiting? Use slowapi library
```

### Deployment Issues
```bash
# Container won't start? Check logs
docker logs <container_id>

# Out of memory in container? Increase memory
docker run -m 4g -p 8000:8000 food-classifier

# Can't access API? Check port mapping
docker run -p 8000:8000 food-classifier
```

## 📈 Performance Benchmarks

Expected metrics (on Food-101):
- **Training time**: 2-4 hours (V100 GPU)
- **Top-1 Accuracy**: 65-75%
- **Top-5 Accuracy**: 85-92%
- **Inference time**: 50-200ms per image
- **Model size**: ~95MB

## 🤝 Contributing

Ways to improve this project:
1. Add more comprehensive tests
2. Implement model versioning
3. Add more deployment examples
4. Create tutorials for beginners
5. Add support for custom datasets

## 📝 License

MIT License - feel free to use for learning and commercial projects

## 🎯 Project Checklist

- [ ] Download and explore Food-101 dataset
- [ ] Train baseline model (5 epochs for testing)
- [ ] Achieve >60% validation accuracy
- [ ] Test inference.py with sample images
- [ ] Run FastAPI locally and test endpoints
- [ ] Create Dockerfile and build image
- [ ] Test Docker container locally
- [ ] Deploy to cloud platform
- [ ] Add monitoring/logging
- [ ] Create simple frontend (optional)
- [ ] Document everything
- [ ] Add to portfolio with demo!

## 💬 Questions?

Common questions:
- **Q**: How long does training take?
  **A**: 2-4 hours on GPU, 24+ hours on CPU

- **Q**: Can I use my own dataset?
  **A**: Yes! Just organize as ImageFolder structure

- **Q**: What GPU do I need?
  **A**: Any modern GPU works. Free options: Google Colab, Kaggle

- **Q**: How to reduce model size?
  **A**: Use quantization, pruning, or smaller backbone

- **Q**: Best way to deploy for beginners?
  **A**: Hugging Face Spaces or Google Cloud Run

## 🌟 Showcase Your Work

Once complete:
1. Deploy to Hugging Face Spaces
2. Create GitHub repository
3. Write blog post about learnings
4. Add to LinkedIn/portfolio
5. Share demo link!

Good luck building your ML engineering project! 🚀