# Docker Quick Start Guide 🐳

Get your Food Classifier API running in Docker in under 5 minutes!

## Prerequisites

```bash
# Check Docker is installed
docker --version
docker-compose --version

# If not installed:
# macOS: brew install docker docker-compose
# Windows: Download Docker Desktop
# Linux: sudo apt-get install docker docker-compose
```

## Option 1: Docker Compose (Recommended)

**Simplest way to run:**

```bash
# 1. Make sure your model is trained
ls -lh models/best_model.pth

# 2. Start everything
docker-compose up -d

# 3. Check it's running
curl http://localhost:8000/health

# 4. Test a prediction
curl -X POST "http://localhost:8000/predict" \
  -F "file=@test_pizza.jpg" | python -m json.tool

# 5. View logs
docker-compose logs -f

# 6. Stop when done
docker-compose down
```

**That's it!** Your API is running at `http://localhost:8000`

---

## Option 2: Manual Docker Commands

```bash
# 1. Build the image
docker build -t food-classifier:latest .

# 2. Run the container
docker run -d \
  --name food-classifier \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models:ro \
  food-classifier:latest

# 3. Check status
docker ps

# 4. View logs
docker logs food-classifier

# 5. Stop container
docker stop food-classifier
docker rm food-classifier
```

---

## Testing Your Docker Container

### Health Check
```bash
curl http://localhost:8000/health
```

Expected output:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2025-10-30T..."
}
```

### Interactive API Docs
Open in browser: `http://localhost:8000/docs`

### Make a Prediction
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "accept: application/json" \
  -F "file=@test_pizza.jpg" \
  -F "top_k=5"
```

### Get All Classes
```bash
curl http://localhost:8000/classes | python -m json.tool
```

---

## Troubleshooting

### Container won't start

```bash
# Check logs
docker logs food-classifier

# Common issues:
# 1. Model file missing
ls models/best_model.pth

# 2. Port already in use
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# 3. Docker daemon not running
docker ps  # Should not error
```

### "Model not found" error

```bash
# Make sure model exists
ls -lh models/best_model.pth

# Rebuild with model
docker build -t food-classifier:latest .
```

### Out of memory

```bash
# Increase Docker memory (Docker Desktop)
# Settings → Resources → Memory: 4GB+

# Or run with memory limit
docker run -m 4g -p 8000:8000 food-classifier
```

### Slow performance

```bash
# Check resource usage
docker stats food-classifier

# Increase CPU allocation in Docker Desktop
# Settings → Resources → CPUs: 4+
```

---

## Quick Commands Reference

```bash
# Build
docker build -t food-classifier .

# Run detached
docker run -d -p 8000:8000 --name food-classifier food-classifier

# Run with logs
docker run -p 8000:8000 food-classifier

# Stop
docker stop food-classifier

# Start again
docker start food-classifier

# Remove
docker rm food-classifier

# View logs
docker logs food-classifier
docker logs -f food-classifier  # Follow

# Execute command in container
docker exec -it food-classifier bash

# Check resource usage
docker stats food-classifier

# Inspect container
docker inspect food-classifier
```

---

## Docker Compose Commands

```bash
# Start services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs
docker-compose logs -f api

# Stop services
docker-compose stop

# Stop and remove
docker-compose down

# Rebuild
docker-compose build
docker-compose up -d --build

# Restart single service
docker-compose restart api

# Scale services
docker-compose up -d --scale api=3
```

---

## Development Workflow

### Code Changes (Python only)

```bash
# Option 1: Use volume mount (no rebuild needed)
docker run -p 8000:8000 \
  -v $(pwd)/app.py:/app/app.py \
  -v $(pwd)/inference.py:/app/inference.py \
  food-classifier

# Option 2: Rebuild
docker-compose up -d --build
```

### Model Updates

```bash
# Just restart (model is mounted as volume)
docker-compose restart api

# Check new model loaded
curl http://localhost:8000/health
```

---

## Production Deployment

### Push to Docker Hub

```bash
# Login
docker login

# Tag image
docker tag food-classifier:latest YOUR_USERNAME/food-classifier:latest

# Push
docker push YOUR_USERNAME/food-classifier:latest

# Others can pull
docker pull YOUR_USERNAME/food-classifier:latest
```

### Deploy to Cloud

**Google Cloud Run:**
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/food-classifier
gcloud run deploy --image gcr.io/PROJECT_ID/food-classifier
```

**AWS ECR + ECS:**
```bash
# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin ACCOUNT.dkr.ecr.REGION.amazonaws.com
docker tag food-classifier:latest ACCOUNT.dkr.ecr.REGION.amazonaws.com/food-classifier:latest
docker push ACCOUNT.dkr.ecr.REGION.amazonaws.com/food-classifier:latest

# Deploy to ECS (via console or CLI)
```

---

## Monitoring in Docker

### View logs
```bash
docker logs food-classifier --tail 100 --follow
```

### Resource usage
```bash
docker stats food-classifier
```

### Health checks
```bash
# Check health status
docker inspect --format='{{.State.Health.Status}}' food-classifier

# Manual health check
curl http://localhost:8000/health
```

---

## Multi-Container Setup

Add to `docker-compose.yml` for full stack:

```yaml
services:
  api:
    # ... existing config ...
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
    depends_on:
      - api
  
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
```

---

## Clean Up

```bash
# Remove container
docker rm food-classifier

# Remove image
docker rmi food-classifier:latest

# Remove all stopped containers
docker container prune

# Remove all unused images
docker image prune -a

# Remove everything (careful!)
docker system prune -a --volumes
```

---

## Tips & Best Practices

1. **Always use volumes for models** - No rebuild needed for updates
2. **Use docker-compose** - Easier than manual commands
3. **Check logs regularly** - `docker logs -f food-classifier`
4. **Monitor resources** - `docker stats`
5. **Use health checks** - Built into our Dockerfile
6. **Tag versions** - `food-classifier:v1.0` not just `latest`
7. **Clean up regularly** - `docker system prune`

---

## Next Steps

- ✅ Container running locally
- [ ] Run production tests
- [ ] Set up CI/CD
- [ ] Deploy to cloud platform
- [ ] Add monitoring
- [ ] Set up logging aggregation

---

## Getting Help

**Container issues:**
```bash
docker logs food-classifier  # Check logs
docker inspect food-classifier  # Check config
docker exec -it food-classifier bash  # Debug inside
```

**Performance issues:**
```bash
docker stats  # Check resource usage
```

**Network issues:**
```bash
docker network ls  # List networks
docker network inspect bridge  # Check network config
```

Happy containerizing! 🐳🚀
