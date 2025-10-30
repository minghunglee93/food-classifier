# Quick Setup Guide 🚀

Follow these steps to get your Food Classification project running!

## Step 1: Create Project Directory

```bash
mkdir food-classifier
cd food-classifier
```

## Step 2: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Verify activation (you should see (venv) in your prompt)
```

## Step 3: Install Dependencies

Save the `requirements.txt` file and install:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Step 4: Download Food-101 Dataset

```bash
# Download (1.1 GB)
wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz

# Or use curl if wget is not available:
curl -O http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz

# Extract
tar -xzf food-101.tar.gz

# Verify structure
ls food-101/
# You should see: images/ meta/ license_agreement.txt README.txt
```

**Windows users:** Download manually from the URL above, then extract using 7-Zip or WinRAR.

## Step 5: Verify Dataset Structure

Your directory should look like this:

```
food-classifier/
├── venv/
├── food-101/
│   ├── images/
│   │   ├── apple_pie/
│   │   ├── baby_back_ribs/
│   │   ├── ... (101 folders total)
│   └── meta/
│       ├── train.txt
│       ├── test.txt
│       └── classes.txt
├── train.py
├── inference.py
├── app.py
└── requirements.txt
```

Check it:
```bash
# Count image folders (should be 101)
ls food-101/images/ | wc -l

# Check train.txt exists
cat food-101/meta/train.txt | head -5
```

## Step 6: Create Models Directory

```bash
mkdir models
```

## Step 7: Test Your Setup

Let's verify everything works before training:

```python
# test_setup.py
from pathlib import Path
import torch
from torchvision import models

print("Testing setup...")
print()

# Check directories
checks = {
    "food-101 directory": Path("food-101").exists(),
    "images directory": Path("food-101/images").exists(),
    "meta directory": Path("food-101/meta").exists(),
    "train.txt": Path("food-101/meta/train.txt").exists(),
    "test.txt": Path("food-101/meta/test.txt").exists(),
    "models directory": Path("models").exists(),
}

for name, exists in checks.items():
    status = "✓" if exists else "✗"
    print(f"{status} {name}")

print()

# Check PyTorch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name(0)}")

print()

# Count images
image_folders = list(Path("food-101/images").glob("*"))
print(f"Image folders found: {len(image_folders)}")

# Count training samples
if Path("food-101/meta/train.txt").exists():
    with open("food-101/meta/train.txt") as f:
        train_count = len(f.readlines())
    print(f"Training samples: {train_count}")

print()
print("Setup test complete!")
```

Run it:
```bash
python test_setup.py
```

## Step 8: Start Training!

### Quick Test (5 minutes on GPU)

First, let's do a quick test to make sure everything works:

Edit `train.py` and temporarily change:
```python
num_epochs = 2  # Just 2 epochs for testing
batch_size = 64  # Larger batches if you have GPU
```

Then run:
```bash
python train.py
```

### Full Training

Once the test works, set it back to full training:
```python
num_epochs = 10  # Or more for better results
batch_size = 32
```

```bash
python train.py
```

**Training time estimates:**
- GPU (NVIDIA RTX 3080): ~2-3 hours
- GPU (Google Colab T4): ~4-6 hours
- CPU: 24+ hours (not recommended)

## Step 9: Monitor Training

Watch for:
- ✓ Loss decreasing each epoch
- ✓ Accuracy increasing
- ✓ Model saving when accuracy improves
- ✗ Out of memory errors (reduce batch_size)

## Using Google Colab (Recommended for GPU)

If you don't have a GPU, use Google Colab:

1. Go to [colab.research.google.com](https://colab.research.google.com)
2. Create new notebook
3. Enable GPU: Runtime → Change runtime type → GPU → Save
4. Run these cells:

```python
# Cell 1: Download dataset
!wget http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
!tar -xzf food-101.tar.gz

# Cell 2: Install dependencies
!pip install torch torchvision tqdm

# Cell 3: Upload train.py
from google.colab import files
uploaded = files.upload()  # Upload your train.py

# Cell 4: Train
!python train.py
```

5. After training, download the model:
```python
from google.colab import files
files.download('models/best_model.pth')
```

## Troubleshooting Common Issues

### Issue: "No such file or directory: './food-101/train'"

**Solution:** The new `train.py` fixes this! The old version expected a different folder structure.

### Issue: Out of memory

**Solution:** Reduce batch size in train.py:
```python
batch_size = 16  # or even 8
```

### Issue: Training too slow

**Solutions:**
1. Use GPU (Google Colab is free!)
2. Reduce number of workers: `num_workers = 0`
3. Use smaller subset for testing first

### Issue: Low accuracy after training

This is normal! Food-101 is challenging:
- 60-70% accuracy is expected for basic training
- 75-85% with more epochs and fine-tuning
- 85%+ with advanced techniques

### Issue: Can't download dataset

Try alternative sources:
```bash
# Kaggle (requires kaggle API)
kaggle datasets download -d dansbecker/food-101

# Or download manually from:
# https://www.kaggle.com/datasets/dansbecker/food-101
```

## Next Steps

Once training completes:

1. ✓ Test inference: `python inference.py models/best_model.pth test_image.jpg`
2. ✓ Start API: `python app.py`
3. ✓ Test API: `python test_api.py`
4. ✓ Deploy to cloud!

## Quick Commands Reference

```bash
# Activate environment
source venv/bin/activate

# Train model
python train.py

# Test inference
python inference.py models/best_model.pth image.jpg

# Run API
python app.py

# Test API
python test_api.py

# Build Docker image
docker build -t food-classifier .

# Run Docker container
docker run -p 8000:8000 food-classifier
```

## Getting Help

- Check logs for error messages
- Make sure all file paths are correct
- Verify dataset downloaded completely
- Try with smaller batch_size if out of memory

Good luck! 🚀
