# Production Testing Guide 🧪

Comprehensive testing strategy for your Food Classification API.

## Test Categories

1. [Unit Tests](#unit-tests)
2. [Integration Tests](#integration-tests)
3. [Load Testing](#load-testing)
4. [Docker Testing](#docker-testing)
5. [Production Smoke Tests](#production-smoke-tests)

---

## Unit Tests

Test individual components in isolation.

Create `tests/test_inference.py`:

```python
import pytest
import torch
from PIL import Image
import numpy as np
from inference import FoodClassifier

@pytest.fixture
def classifier():
    """Load classifier once for all tests"""
    return FoodClassifier('models/best_model.pth')

@pytest.fixture
def sample_image():
    """Create a dummy image for testing"""
    img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    return Image.fromarray(img_array)

def test_model_loads(classifier):
    """Test model loads successfully"""
    assert classifier.model is not None
    assert len(classifier.class_names) == 101

def test_prediction_format(classifier, sample_image):
    """Test prediction returns correct format"""
    result = classifier.predict(sample_image, top_k=5)
    
    assert 'predictions' in result
    assert 'top_prediction' in result
    assert 'confidence' in result
    assert len(result['predictions']) == 5
    assert isinstance(result['confidence'], float)
    assert 0 <= result['confidence'] <= 1

def test_top_k_parameter(classifier, sample_image):
    """Test different top_k values"""
    for k in [1, 3, 5, 10]:
        result = classifier.predict(sample_image, top_k=k)
        assert len(result['predictions']) == k

def test_batch_prediction(classifier, sample_image):
    """Test batch predictions"""
    images = [sample_image] * 3
    results = classifier.predict_batch(images)
    
    assert len(results) == 3
    assert all('predictions' in r for r in results)

def test_invalid_image():
    """Test handling of invalid images"""
    classifier = FoodClassifier('models/best_model.pth')
    
    with pytest.raises(ValueError):
        classifier.predict("not_an_image")
```

Run unit tests:
```bash
pytest tests/test_inference.py -v
```

---

## Integration Tests

Test API endpoints and their interactions.

Create `tests/test_api.py`:

```python
import pytest
from fastapi.testclient import TestClient
from app import app
from PIL import Image
import io

client = TestClient(app)

def create_test_image():
    """Create a test image in memory"""
    img = Image.new('RGB', (224, 224), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes

def test_health_endpoint():
    """Test health check"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    assert data['model_loaded'] == True

def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert 'message' in response.json()

def test_get_classes():
    """Test classes endpoint"""
    response = client.get("/classes")
    assert response.status_code == 200
    data = response.json()
    assert 'classes' in data
    assert data['total'] == 101

def test_predict_endpoint():
    """Test prediction endpoint"""
    img_bytes = create_test_image()
    
    response = client.post(
        "/predict",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        params={"top_k": 5}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert 'predictions' in data
    assert 'top_prediction' in data
    assert 'confidence' in data
    assert len(data['predictions']) == 5

def test_predict_invalid_file_type():
    """Test rejection of invalid file types"""
    response = client.post(
        "/predict",
        files={"file": ("test.txt", b"not an image", "text/plain")}
    )
    
    assert response.status_code == 400

def test_predict_invalid_top_k():
    """Test invalid top_k parameter"""
    img_bytes = create_test_image()
    
    response = client.post(
        "/predict",
        files={"file": ("test.jpg", img_bytes, "image/jpeg")},
        params={"top_k": 999}
    )
    
    assert response.status_code == 400

def test_batch_predict():
    """Test batch prediction"""
    img_bytes1 = create_test_image()
    img_bytes2 = create_test_image()
    
    response = client.post(
        "/predict_batch",
        files=[
            ("files", ("test1.jpg", img_bytes1, "image/jpeg")),
            ("files", ("test2.jpg", img_bytes2, "image/jpeg"))
        ]
    )
    
    assert response.status_code == 200
    data = response.json()
    assert 'results' in data
    assert len(data['results']) == 2

def test_batch_size_limit():
    """Test batch size limit enforcement"""
    files = [
        ("files", ("test.jpg", create_test_image(), "image/jpeg"))
        for _ in range(15)
    ]
    
    response = client.post("/predict_batch", files=files)
    assert response.status_code == 400
```

Run integration tests:
```bash
pytest tests/test_api.py -v
```

---

## Load Testing

Test API performance under load.

### Using Locust

Create `tests/locustfile.py`:

```python
from locust import HttpUser, task, between
import io
from PIL import Image

class FoodAPIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Create test image once per user"""
        img = Image.new('RGB', (224, 224), color='blue')
        self.img_bytes = io.BytesIO()
        img.save(self.img_bytes, format='JPEG')
        self.img_bytes.seek(0)
    
    @task(3)
    def predict(self):
        """Test prediction endpoint (most common)"""
        self.img_bytes.seek(0)
        self.client.post(
            "/predict",
            files={"file": ("test.jpg", self.img_bytes, "image/jpeg")},
            params={"top_k": 5}
        )
    
    @task(1)
    def health_check(self):
        """Test health endpoint"""
        self.client.get("/health")
    
    @task(1)
    def get_classes(self):
        """Test classes endpoint"""
        self.client.get("/classes")
```

Install and run:
```bash
# Install Locust
pip install locust

# Run load test
locust -f tests/locustfile.py --host=http://localhost:8000

# Open browser to http://localhost:8089
# Set users (e.g., 50) and spawn rate (e.g., 10)
# Watch metrics!
```

### Using Apache Bench

Quick load test:
```bash
# Install Apache Bench
# macOS: brew install httpd
# Ubuntu: apt-get install apache2-utils

# Test health endpoint
ab -n 1000 -c 10 http://localhost:8000/health

# Results show:
# - Requests per second
# - Time per request
# - Transfer rate
```

### Performance Benchmarks

Target metrics:
- **Latency (p50)**: < 200ms
- **Latency (p95)**: < 500ms
- **Latency (p99)**: < 1000ms
- **Throughput**: > 10 requests/sec (single instance)
- **Error rate**: < 0.1%

---

## Docker Testing

Test containerized application.

### Basic Docker Tests

```bash
# Build and test
docker build -t food-classifier:test .

# Run tests in container
docker run --rm food-classifier:test pytest

# Test with mounted volume
docker run --rm \
  -v $(pwd)/models:/app/models:ro \
  -p 8000:8000 \
  food-classifier:test

# Test health check
sleep 10  # Wait for startup
curl http://localhost:8000/health

# Cleanup
docker stop $(docker ps -q --filter ancestor=food-classifier:test)
```

### Container Security Scan

```bash
# Install Trivy
brew install trivy  # macOS
# or: apt-get install trivy

# Scan for vulnerabilities
trivy image food-classifier:latest

# Scan with severity threshold
trivy image --severity HIGH,CRITICAL food-classifier:latest
```

### Container Testing Script

Create `test_docker.sh`:

```bash
#!/bin/bash

echo "Building Docker image..."
docker build -t food-classifier:test . || exit 1

echo "Starting container..."
docker run -d --name test-api -p 8000:8000 food-classifier:test

echo "Waiting for startup..."
sleep 15

echo "Testing health endpoint..."
response=$(curl -s http://localhost:8000/health)
if [[ $response == *"healthy"* ]]; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
    docker logs test-api
    docker stop test-api && docker rm test-api
    exit 1
fi

echo "Testing prediction endpoint..."
# Add your test here

echo "Cleaning up..."
docker stop test-api && docker rm test-api

echo "✓ All Docker tests passed!"
```

Run it:
```bash
chmod +x test_docker.sh
./test_docker.sh
```

---

## Production Smoke Tests

Quick tests to verify deployment.

Create `tests/smoke_test.py`:

```python
import requests
import sys

def smoke_test(base_url):
    """Run smoke tests against deployed API"""
    
    print(f"Testing {base_url}...")
    
    tests = []
    
    # Test 1: Health check
    try:
        r = requests.get(f"{base_url}/health", timeout=10)
        tests.append(("Health Check", r.status_code == 200))
    except Exception as e:
        tests.append(("Health Check", False))
        print(f"  Error: {e}")
    
    # Test 2: Get classes
    try:
        r = requests.get(f"{base_url}/classes", timeout=10)
        tests.append(("Get Classes", r.status_code == 200 and r.json()['total'] == 101))
    except Exception as e:
        tests.append(("Get Classes", False))
    
    # Test 3: API documentation
    try:
        r = requests.get(f"{base_url}/docs", timeout=10)
        tests.append(("API Docs", r.status_code == 200))
    except Exception as e:
        tests.append(("API Docs", False))
    
    # Results
    print("\nResults:")
    for name, passed in tests:
        status = "✓" if passed else "✗"
        print(f"  {status} {name}")
    
    all_passed = all(passed for _, passed in tests)
    
    if all_passed:
        print("\n✓ All smoke tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed!")
        return 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python smoke_test.py <base_url>")
        print("Example: python smoke_test.py https://your-api.com")
        sys.exit(1)
    
    base_url = sys.argv[1].rstrip('/')
    sys.exit(smoke_test(base_url))
```

Use it:
```bash
# Test production
python tests/smoke_test.py https://your-api.com

# Test staging
python tests/smoke_test.py https://staging-api.com

# Test local
python tests/smoke_test.py http://localhost:8000
```

---

## Continuous Integration

### GitHub Actions Workflow

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run unit tests
      run: pytest tests/test_inference.py -v
    
    - name: Run integration tests
      run: pytest tests/test_api.py -v
    
    - name: Build Docker image
      run: docker build -t food-classifier:test .
    
    - name: Test Docker container
      run: |
        docker run -d --name test-api -p 8000:8000 food-classifier:test
        sleep 15
        curl http://localhost:8000/health
        docker stop test-api
```

---

## Test Organization

```
tests/
├── __init__.py
├── test_inference.py      # Unit tests for model
├── test_api.py            # Integration tests for API
├── locustfile.py          # Load testing
├── smoke_test.py          # Production smoke tests
└── conftest.py            # Pytest fixtures

pytest.ini                 # Pytest configuration
```

Create `pytest.ini`:
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

---

## Running All Tests

Create `run_tests.sh`:

```bash
#!/bin/bash

echo "=========================================="
echo "Running Food Classifier Test Suite"
echo "=========================================="

# Unit tests
echo "\n1. Running unit tests..."
pytest tests/test_inference.py -v || exit 1

# Integration tests
echo "\n2. Running integration tests..."
pytest tests/test_api.py -v || exit 1

# Docker tests
echo "\n3. Testing Docker build..."
docker build -t food-classifier:test . || exit 1

# Load tests (optional)
# echo "\n4. Running load tests..."
# locust -f tests/locustfile.py --headless -u 10 -r 2 --run-time 30s

echo "\n=========================================="
echo "✓ All tests passed!"
echo "=========================================="
```

Run everything:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

---

## Monitoring in Production

### Application Metrics

Add to `app.py`:
```python
from prometheus_client import Counter, Histogram
import time

# Metrics
request_count = Counter('requests_total', 'Total requests')
request_duration = Histogram('request_duration_seconds', 'Request duration')
prediction_count = Counter('predictions_total', 'Total predictions')

@app.middleware("http")
async def metrics_middleware(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    request_count.inc()
    request_duration.observe(duration)
    
    return response
```

### Health Monitoring

External monitoring services:
- **UptimeRobot**: Free, checks every 5 minutes
- **Pingdom**: More features, paid
- **Better Uptime**: Status pages included

---

## Test Checklist

Before deploying:

- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Load tests show acceptable performance
- [ ] Docker image builds successfully
- [ ] Container passes health checks
- [ ] Security scan shows no critical vulnerabilities
- [ ] Smoke tests pass on staging
- [ ] Monitoring configured
- [ ] Alerts set up

You're ready to deploy! 🚀
