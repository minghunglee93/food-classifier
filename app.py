"""
FastAPI application for Food Classification
Provides REST API endpoints for image classification
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
import io
import logging
from datetime import datetime
from typing import Optional
import uvicorn

# Assuming inference.py is in the same directory
from inference import FoodClassifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Food Classification API",
    description="API for classifying food images into 101 categories",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global classifier instance
classifier = None

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    global classifier
    model_path = "./models/best_model.pth"
    
    try:
        logger.info("Loading model...")
        classifier = FoodClassifier(model_path)
        logger.info("Model loaded successfully!")
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Food Classification API",
        "version": "1.0.0",
        "endpoints": {
            "POST /predict": "Classify a food image",
            "GET /health": "Health check",
            "GET /classes": "List all food classes"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": classifier is not None,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/classes")
async def get_classes():
    """Get list of all food classes the model can predict"""
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "classes": classifier.class_names,
        "total": len(classifier.class_names)
    }

def validate_image(file: UploadFile) -> None:
    """Validate uploaded image file"""
    # Check file extension
    allowed_extensions = {'jpg', 'jpeg', 'png', 'webp'}
    file_ext = file.filename.split('.')[-1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {allowed_extensions}"
        )
    
    # Check file size (limit to 10MB)
    max_size = 10 * 1024 * 1024  # 10MB in bytes
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {max_size / (1024*1024)}MB"
        )

@app.post("/predict")
async def predict_food(
    file: UploadFile = File(...),
    top_k: Optional[int] = 5
):
    """
    Classify a food image
    
    Args:
        file: Image file to classify
        top_k: Number of top predictions to return (default: 5)
        
    Returns:
        JSON with predictions and confidence scores
    """
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Validate parameters
    if top_k < 1 or top_k > 20:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 20"
        )
    
    try:
        # Validate file
        validate_image(file)
        
        # Read and process image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        
        # Log request
        logger.info(f"Processing image: {file.filename}, size: {image.size}")
        
        # Make prediction
        result = classifier.predict(image, top_k=top_k)
        
        # Log result
        logger.info(
            f"Prediction: {result['top_prediction']} "
            f"(confidence: {result['confidence']:.2%})"
        )
        
        return JSONResponse(content={
            "success": True,
            "filename": file.filename,
            "predictions": result['predictions'],
            "top_prediction": result['top_prediction'],
            "confidence": result['confidence'],
            "timestamp": datetime.now().isoformat()
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@app.post("/predict_batch")
async def predict_batch(
    files: list[UploadFile] = File(...),
    top_k: Optional[int] = 5
):
    """
    Classify multiple food images
    
    Args:
        files: List of image files to classify
        top_k: Number of top predictions per image
        
    Returns:
        JSON with predictions for all images
    """
    if classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Limit batch size
    max_batch_size = 10
    if len(files) > max_batch_size:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum batch size is {max_batch_size} images"
        )
    
    results = []
    
    for file in files:
        try:
            validate_image(file)
            contents = await file.read()
            image = Image.open(io.BytesIO(contents)).convert('RGB')
            
            result = classifier.predict(image, top_k=top_k)
            results.append({
                "filename": file.filename,
                "success": True,
                **result
            })
            
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {e}")
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e)
            })
    
    return JSONResponse(content={
        "success": True,
        "total_images": len(files),
        "results": results,
        "timestamp": datetime.now().isoformat()
    })

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
