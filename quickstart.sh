#!/bin/bash

# Food Classifier - Quick Start Script
# This script helps you get up and running quickly

set -e  # Exit on error

echo "=========================================="
echo "Food Classifier Quick Start"
echo "=========================================="
echo

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check prerequisites
echo "Checking prerequisites..."

# Check Python
if command -v python3 &> /dev/null; then
    print_success "Python 3 found: $(python3 --version)"
else
    print_error "Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Check Docker
if command -v docker &> /dev/null; then
    print_success "Docker found: $(docker --version)"
    DOCKER_AVAILABLE=true
else
    print_warning "Docker not found. Skipping Docker steps."
    DOCKER_AVAILABLE=false
fi

echo

# Main menu
echo "What would you like to do?"
echo "1) Full setup (train model + build Docker + test)"
echo "2) Just build Docker image"
echo "3) Run Docker container"
echo "4) Run tests"
echo "5) Deploy to cloud (interactive)"
echo "6) Quick demo (skip training, use sample)"
echo
read -p "Enter choice [1-6]: " choice

case $choice in
    1)
        echo
        echo "=========================================="
        echo "Full Setup"
        echo "=========================================="
        
        # Check for dataset
        if [ ! -d "food-101" ]; then
            print_warning "Dataset not found. Downloading..."
            wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
            tar -xzf food-101.tar.gz
            print_success "Dataset downloaded and extracted"
        else
            print_success "Dataset already exists"
        fi
        
        # Setup Python environment
        if [ ! -d "venv" ]; then
            print_warning "Creating virtual environment..."
            python3 -m venv venv
            print_success "Virtual environment created"
        fi
        
        source venv/bin/activate
        print_success "Virtual environment activated"
        
        # Install dependencies
        print_warning "Installing dependencies..."
        pip install -q --upgrade pip
        pip install -q -r requirements.txt
        print_success "Dependencies installed"
        
        # Train model
        if [ ! -f "models/best_model.pth" ]; then
            print_warning "Training model (this will take a while)..."
            echo "You can monitor progress in another terminal."
            python train.py
            print_success "Model trained!"
        else
            print_success "Model already exists"
        fi
        
        # Build Docker
        if [ "$DOCKER_AVAILABLE" = true ]; then
            print_warning "Building Docker image..."
            docker build -t food-classifier:latest .
            print_success "Docker image built"
        fi
        
        # Run tests
        print_warning "Running tests..."
        if [ -f "test_pizza.jpg" ] || [ -f "food-101/images/pizza/1001.jpg" ]; then
            [ ! -f "test_pizza.jpg" ] && cp food-101/images/pizza/1001.jpg test_pizza.jpg
            python test_api.py
        else
            print_warning "No test image found, skipping image tests"
        fi
        
        print_success "Setup complete!"
        echo
        echo "Next steps:"
        echo "  1. Start API: python app.py"
        echo "  2. Or use Docker: docker-compose up"
        echo "  3. Visit: http://localhost:8000/docs"
        ;;
        
    2)
        echo
        echo "=========================================="
        echo "Building Docker Image"
        echo "=========================================="
        
        if [ ! -f "models/best_model.pth" ]; then
            print_error "Model not found! Train the model first with: python train.py"
            exit 1
        fi
        
        print_warning "Building Docker image..."
        docker build -t food-classifier:latest .
        print_success "Docker image built successfully!"
        
        echo
        echo "Run with: docker run -p 8000:8000 food-classifier"
        echo "Or use: docker-compose up"
        ;;
        
    3)
        echo
        echo "=========================================="
        echo "Running Docker Container"
        echo "=========================================="
        
        # Check if image exists
        if ! docker images food-classifier:latest | grep -q food-classifier; then
            print_error "Docker image not found. Build it first with option 2."
            exit 1
        fi
        
        # Stop existing container
        docker stop food-classifier 2>/dev/null || true
        docker rm food-classifier 2>/dev/null || true
        
        print_warning "Starting container..."
        docker run -d \
            --name food-classifier \
            -p 8000:8000 \
            -v $(pwd)/models:/app/models:ro \
            food-classifier:latest
        
        print_success "Container started!"
        
        echo
        echo "Waiting for API to be ready..."
        sleep 10
        
        if curl -s http://localhost:8000/health | grep -q healthy; then
            print_success "API is healthy!"
            echo
            echo "Access the API at:"
            echo "  - Interactive docs: http://localhost:8000/docs"
            echo "  - Health check: http://localhost:8000/health"
            echo
            echo "View logs: docker logs -f food-classifier"
            echo "Stop container: docker stop food-classifier"
        else
            print_error "API not responding. Check logs: docker logs food-classifier"
        fi
        ;;
        
    4)
        echo
        echo "=========================================="
        echo "Running Tests"
        echo "=========================================="
        
        if [ ! -d "venv" ]; then
            print_warning "Setting up test environment..."
            python3 -m venv venv
        fi
        
        source venv/bin/activate
        pip install -q pytest requests
        
        # Get test image
        if [ ! -f "test_pizza.jpg" ]; then
            if [ -f "food-101/images/pizza/1001.jpg" ]; then
                cp food-101/images/pizza/1001.jpg test_pizza.jpg
                print_success "Test image ready"
            else
                print_warning "No test image available"
            fi
        fi
        
        # Start API if not running
        if ! curl -s http://localhost:8000/health &>/dev/null; then
            print_warning "Starting API..."
            python app.py &
            API_PID=$!
            sleep 5
        fi
        
        print_warning "Running tests..."
        python test_api.py
        
        # Cleanup
        [ ! -z "$API_PID" ] && kill $API_PID 2>/dev/null || true
        ;;
        
    5)
        echo
        echo "=========================================="
        echo "Cloud Deployment"
        echo "=========================================="
        echo
        echo "Choose deployment platform:"
        echo "1) Hugging Face Spaces (Free, easiest)"
        echo "2) Google Cloud Run (Serverless)"
        echo "3) AWS Elastic Beanstalk"
        echo "4) Railway"
        echo
        read -p "Enter choice [1-4]: " platform
        
        case $platform in
            1)
                echo
                print_warning "Deploying to Hugging Face Spaces..."
                echo
                echo "Steps:"
                echo "1. Create account at https://huggingface.co"
                echo "2. Create new Space with Docker SDK"
                echo "3. Push your code:"
                echo
                echo "   git clone https://huggingface.co/spaces/YOUR_USERNAME/food-classifier"
                echo "   cd food-classifier"
                echo "   cp ../Dockerfile ../app.py ../inference.py ../requirements.txt ."
                echo "   cp -r ../models ."
                echo "   git lfs track '*.pth'"
                echo "   git add ."
                echo "   git commit -m 'Initial deployment'"
                echo "   git push"
                echo
                read -p "Press Enter to continue..."
                ;;
            2)
                echo
                print_warning "Deploying to Google Cloud Run..."
                
                if ! command -v gcloud &> /dev/null; then
                    print_error "gcloud CLI not found. Install from: https://cloud.google.com/sdk/docs/install"
                    exit 1
                fi
                
                read -p "Enter your GCP project ID: " project_id
                
                gcloud builds submit --tag gcr.io/$project_id/food-classifier
                gcloud run deploy food-classifier \
                    --image gcr.io/$project_id/food-classifier \
                    --platform managed \
                    --region us-central1 \
                    --allow-unauthenticated
                
                print_success "Deployed to Google Cloud Run!"
                ;;
            3)
                echo
                print_warning "Deploying to AWS Elastic Beanstalk..."
                
                if ! command -v eb &> /dev/null; then
                    print_error "EB CLI not found. Install with: pip install awsebcli"
                    exit 1
                fi
                
                eb init -p docker food-classifier
                eb create food-classifier-env
                
                print_success "Deployed to AWS!"
                ;;
            4)
                echo
                print_warning "Deploying to Railway..."
                
                if ! command -v railway &> /dev/null; then
                    print_error "Railway CLI not found. Install with: npm i -g @railway/cli"
                    exit 1
                fi
                
                railway init
                railway up
                
                print_success "Deployed to Railway!"
                ;;
        esac
        ;;
        
    6)
        echo
        echo "=========================================="
        echo "Quick Demo Mode"
        echo "=========================================="
        print_warning "This mode skips training and uses a lightweight setup"
        echo
        
        if [ ! -d "venv" ]; then
            python3 -m venv venv
        fi
        
        source venv/bin/activate
        pip install -q fastapi uvicorn pillow torch torchvision
        
        print_warning "Starting demo API (without trained model)..."
        echo "Note: Predictions will be random since no model is loaded"
        echo
        echo "Visit: http://localhost:8000/docs"
        echo "Press Ctrl+C to stop"
        echo
        
        python app.py
        ;;
        
    *)
        print_error "Invalid choice"
        exit 1
        ;;
esac
