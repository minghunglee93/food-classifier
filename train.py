"""
Food-101 Image Classifier with Transfer Learning
This script trains a CNN to classify 101 different food categories.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms, models
from PIL import Image
import os
from tqdm import tqdm
from pathlib import Path
import ssl

# Fix SSL certificate issue when downloading pretrained models
ssl._create_default_https_context = ssl._create_unverified_context

# Configuration
class Config:
    # Paths
    data_dir = './food-101'  # Root directory of extracted Food-101
    images_dir = './food-101/images'
    meta_dir = './food-101/meta'
    model_save_path = './models'
    
    # Training params
    num_classes = 101
    batch_size = 256  # Increase if you have GPU memory (try 128, 256)
    num_epochs = 5
    learning_rate = 0.001
    num_workers = 4  # Increase to 8 if you have many CPU cores
    
    # Model
    img_size = 224
    pretrained = True
    
    # Device - Support for Apple Silicon
    if torch.cuda.is_available():
        device = torch.device('cuda')
    elif torch.backends.mps.is_available():
        device = torch.device('mps')
    else:
        device = torch.device('cpu')

class Food101Dataset(Dataset):
    """Custom Dataset for Food-101"""
    
    def __init__(self, data_dir, split='train', transform=None):
        """
        Args:
            data_dir: Root directory of Food-101
            split: 'train' or 'test'
            transform: torchvision transforms
        """
        self.data_dir = Path(data_dir)
        self.images_dir = self.data_dir / 'images'
        self.transform = transform
        
        # Read image paths from meta files
        split_file = self.data_dir / 'meta' / f'{split}.txt'
        
        if not split_file.exists():
            raise FileNotFoundError(
                f"Split file not found: {split_file}\n"
                f"Please download Food-101 from: http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz\n"
                f"Extract it so you have: {self.data_dir}/images/ and {self.data_dir}/meta/"
            )
        
        # Load image paths and labels
        self.samples = []
        self.classes = []
        
        with open(split_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    # Format: class_name/image_name
                    class_name = line.split('/')[0]
                    if class_name not in self.classes:
                        self.classes.append(class_name)
                    
                    img_path = self.images_dir / f"{line}.jpg"
                    if img_path.exists():
                        self.samples.append((str(img_path), class_name))
        
        self.classes.sort()  # Ensure consistent ordering
        self.class_to_idx = {cls: idx for idx, cls in enumerate(self.classes)}
        
        print(f"Loaded {len(self.samples)} images for {split} split")
        print(f"Found {len(self.classes)} classes")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path, class_name = self.samples[idx]
        
        # Load image
        image = Image.open(img_path).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        # Get label
        label = self.class_to_idx[class_name]
        
        return image, label

def get_data_transforms():
    """Define data augmentation and preprocessing"""
    train_transform = transforms.Compose([
        transforms.RandomResizedCrop(Config.img_size),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                           std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(Config.img_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                           std=[0.229, 0.224, 0.225])
    ])
    
    return train_transform, val_transform

def create_dataloaders():
    """Create training and validation dataloaders"""
    train_transform, val_transform = get_data_transforms()
    
    train_dataset = Food101Dataset(
        Config.data_dir,
        split='train',
        transform=train_transform
    )
    
    val_dataset = Food101Dataset(
        Config.data_dir,
        split='test',
        transform=val_transform
    )
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=Config.batch_size,
        shuffle=True,
        num_workers=Config.num_workers,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=Config.batch_size,
        shuffle=False,
        num_workers=Config.num_workers,
        pin_memory=True
    )
    
    return train_loader, val_loader, train_dataset.classes

def create_model():
    """Create model with transfer learning"""
    # Load pretrained ResNet50
    model = models.resnet50(pretrained=Config.pretrained)
    
    # Freeze early layers (optional - comment out to fine-tune all layers)
    for param in model.parameters():
        param.requires_grad = False
    
    # Replace final layer for our number of classes
    num_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(num_features, Config.num_classes)
    )
    
    return model.to(Config.device)

def train_epoch(model, train_loader, criterion, optimizer, scaler=None):
    """Train for one epoch"""
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    
    pbar = tqdm(train_loader, desc='Training')
    for inputs, labels in pbar:
        inputs, labels = inputs.to(Config.device), labels.to(Config.device)
        
        optimizer.zero_grad()
        
        # Mixed precision training
        if scaler is not None:
            with torch.cuda.amp.autocast():
                outputs = model(inputs)
                loss = criterion(outputs, labels)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        else:
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
        
        running_loss += loss.item()
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()
        
        pbar.set_postfix({
            'loss': f'{running_loss/total:.4f}',
            'acc': f'{100*correct/total:.2f}%'
        })
    
    return running_loss / len(train_loader), 100 * correct / total

def validate(model, val_loader, criterion):
    """Validate the model"""
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for inputs, labels in tqdm(val_loader, desc='Validation'):
            inputs, labels = inputs.to(Config.device), labels.to(Config.device)
            
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    
    return running_loss / len(val_loader), 100 * correct / total

def main():
    print("="*60)
    print("FOOD-101 CLASSIFIER TRAINING")
    print("="*60)
    print(f"Using device: {Config.device}")
    print(f"Config: {Config}")
    
    # Check if data exists
    if not Path(Config.data_dir).exists():
        print(f"\n❌ ERROR: Data directory not found: {Config.data_dir}")
        print("\nPlease download Food-101 dataset:")
        print("1. Download: wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz")
        print("2. Extract: tar -xzf food-101.tar.gz")
        print("3. You should have: food-101/images/ and food-101/meta/")
        return
    
    # Create model save directory
    os.makedirs(Config.model_save_path, exist_ok=True)
    
    # Load data
    print("\nLoading datasets...")
    try:
        train_loader, val_loader, class_names = create_dataloaders()
        print(f"Training samples: {len(train_loader.dataset)}")
        print(f"Validation samples: {len(val_loader.dataset)}")
        print(f"Number of classes: {len(class_names)}")
    except FileNotFoundError as e:
        print(f"\n❌ ERROR: {e}")
        return
    
    # Create model
    print("\nCreating model...")
    model = create_model()
    print(f"Model parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=Config.learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=2, verbose=True
    )
    
    # Mixed precision training for speed (only on GPU)
    scaler = torch.cuda.amp.GradScaler() if torch.cuda.is_available() else None
    if scaler:
        print("Using mixed precision training (faster!)")
    
    # Training loop
    best_val_acc = 0.0
    
    print(f"\nStarting training for {Config.num_epochs} epochs...")
    print("="*60)
    
    for epoch in range(Config.num_epochs):
        print(f"\nEpoch {epoch+1}/{Config.num_epochs}")
        print("-" * 60)
        
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, scaler)
        val_loss, val_acc = validate(model, val_loader, criterion)
        
        print(f"\nTrain Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%")
        print(f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")
        
        # Learning rate scheduling
        scheduler.step(val_loss)
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            checkpoint_path = os.path.join(Config.model_save_path, 'best_model.pth')
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'val_acc': val_acc,
                'class_names': class_names
            }, checkpoint_path)
            print(f"✓ Model saved to {checkpoint_path}")
            print(f"  Best validation accuracy: {best_val_acc:.2f}%")
    
    print("\n" + "="*60)
    print(f"Training complete! Best validation accuracy: {best_val_acc:.2f}%")
    print(f"Model saved to: {Config.model_save_path}/best_model.pth")
    print("="*60)

if __name__ == "__main__":
    main()
