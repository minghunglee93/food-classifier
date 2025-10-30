"""
Inference module for Food-101 classifier
Handles model loading and prediction
"""

import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import json

class FoodClassifier:
    def __init__(self, model_path, device=None):
        """
        Initialize the classifier
        
        Args:
            model_path: Path to the saved model checkpoint
            device: torch device (defaults to best available: cuda > mps > cpu)
        """
        if device is None:
            if torch.cuda.is_available():
                device = torch.device('cuda')
            elif torch.backends.mps.is_available():
                device = torch.device('mps')
            else:
                device = torch.device('cpu')
        
        self.device = device
        self.model = None
        self.class_names = None
        self.transform = self._get_transform()
        self.load_model(model_path)
    
    def _get_transform(self):
        """Get the image preprocessing transform"""
        return transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def load_model(self, model_path):
        """Load the trained model"""
        # Load checkpoint
        checkpoint = torch.load(model_path, map_location=self.device)
        self.class_names = checkpoint['class_names']
        
        # Create model architecture
        model = models.resnet50(pretrained=False)
        num_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(0.5),
            nn.Linear(num_features, len(self.class_names))
        )
        
        # Load weights
        model.load_state_dict(checkpoint['model_state_dict'])
        model = model.to(self.device)
        model.eval()
        
        self.model = model
        print(f"Model loaded successfully! Classes: {len(self.class_names)}")
    
    def preprocess_image(self, image):
        """
        Preprocess image for inference
        
        Args:
            image: PIL Image or path to image file
            
        Returns:
            Preprocessed tensor
        """
        if isinstance(image, str):
            image = Image.open(image).convert('RGB')
        elif not isinstance(image, Image.Image):
            raise ValueError("Image must be PIL Image or path to image file")
        
        return self.transform(image).unsqueeze(0).to(self.device)
    
    def predict(self, image, top_k=5):
        """
        Make prediction on a single image
        
        Args:
            image: PIL Image or path to image file
            top_k: Number of top predictions to return
            
        Returns:
            Dictionary with predictions and probabilities
        """
        # Preprocess
        input_tensor = self.preprocess_image(image)
        
        # Inference
        with torch.no_grad():
            outputs = self.model(input_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
        
        # Get top-k predictions
        top_probs, top_indices = torch.topk(probabilities, top_k)
        top_probs = top_probs.cpu().numpy()[0]
        top_indices = top_indices.cpu().numpy()[0]
        
        # Format results
        predictions = []
        for prob, idx in zip(top_probs, top_indices):
            predictions.append({
                'class': self.class_names[idx],
                'confidence': float(prob)
            })
        
        return {
            'predictions': predictions,
            'top_prediction': predictions[0]['class'],
            'confidence': predictions[0]['confidence']
        }
    
    def predict_batch(self, images, top_k=5):
        """
        Make predictions on multiple images
        
        Args:
            images: List of PIL Images or paths
            top_k: Number of top predictions per image
            
        Returns:
            List of prediction dictionaries
        """
        results = []
        for image in images:
            try:
                result = self.predict(image, top_k)
                results.append(result)
            except Exception as e:
                results.append({'error': str(e)})
        
        return results

# Example usage
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python inference.py <model_path> <image_path>")
        sys.exit(1)
    
    model_path = sys.argv[1]
    image_path = sys.argv[2]
    
    # Initialize classifier
    classifier = FoodClassifier(model_path)
    
    # Make prediction
    result = classifier.predict(image_path, top_k=5)
    
    print(f"\n{'='*60}")
    print(f"Top Prediction: {result['top_prediction']}")
    print(f"Confidence: {result['confidence']:.2%}")
    print(f"\n{'='*60}")
    print("All predictions:")
    for i, pred in enumerate(result['predictions'], 1):
        print(f"{i}. {pred['class']}: {pred['confidence']:.2%}")
