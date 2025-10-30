# Git Repository Setup Guide 📝

Quick guide to set up your Git repository and push to GitHub.

## Initial Setup

### 1. Initialize Git Repository

```bash
# Initialize git in your project directory
git init

# Add all files
git add .

# Check what will be committed
git status

# First commit
git commit -m "Initial commit: Food Classification API"
```

### 2. Create GitHub Repository

**Option A: Via GitHub Website**
1. Go to https://github.com/new
2. Repository name: `food-classification-api`
3. Description: "Production-ready food image classification API using ResNet50 and FastAPI"
4. Choose Public or Private
5. **Don't** initialize with README (we already have one)
6. Click "Create repository"

**Option B: Via GitHub CLI**
```bash
# Install GitHub CLI if needed
# macOS: brew install gh
# Windows: winget install GitHub.cli

# Login
gh auth login

# Create repo
gh repo create food-classification-api --public --source=. --remote=origin
```

### 3. Connect and Push

```bash
# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/food-classification-api.git

# Verify remote
git remote -v

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Handling Large Model Files

Your trained model (`best_model.pth`) is ~100MB. You have two options:

### Option 1: Git LFS (Recommended)

Git Large File Storage handles large files efficiently.

```bash
# Install Git LFS
# macOS: brew install git-lfs
# Windows: Already included in Git for Windows
# Linux: sudo apt-get install git-lfs

# Initialize Git LFS
git lfs install

# Track model files
git lfs track "*.pth"
git lfs track "*.pt"

# Add .gitattributes
git add .gitattributes

# Add and commit model
git add models/best_model.pth
git commit -m "Add trained model with Git LFS"
git push
```

### Option 2: Store Model Externally

Keep model out of Git and download separately.

```bash
# Model stays in .gitignore
# Upload to cloud storage (Google Drive, Dropbox, S3)

# Create download script
cat > download_model.sh << 'EOF'
#!/bin/bash
echo "Downloading model..."
# Example with wget
wget -O models/best_model.pth "YOUR_MODEL_DOWNLOAD_URL"
echo "Model downloaded!"
EOF

chmod +x download_model.sh

# Users run this after cloning
./download_model.sh
```

**Update README with download instructions:**
```markdown
## Setup

1. Clone the repository
2. Download the model:
   - [Google Drive link]
   - Or run: `./download_model.sh`
3. Place in `models/best_model.pth`
```

---

## Repository Structure

After setup, your repo should look like:

```
food-classification-api/
├── .git/
├── .github/
│   └── workflows/           # CI/CD (optional)
├── models/
│   ├── .gitkeep
│   └── best_model.pth      # With Git LFS or ignored
├── tests/
│   ├── test_api.py
│   └── test_inference.py
├── .gitignore
├── .gitattributes
├── .dockerignore
├── app.py
├── inference.py
├── train.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
├── DEPLOYMENT.md
├── TESTING.md
└── LICENSE
```

---

## Best Practices

### Commit Messages

Use clear, descriptive commit messages:

```bash
# Good
git commit -m "Add rate limiting to API endpoints"
git commit -m "Fix: Handle invalid image formats correctly"
git commit -m "Docs: Update deployment instructions for GCP"

# Bad
git commit -m "fixes"
git commit -m "update"
git commit -m "changes"
```

### Branching Strategy

```bash
# Create feature branch
git checkout -b feature/add-authentication

# Make changes and commit
git add .
git commit -m "Add API key authentication"

# Push branch
git push -u origin feature/add-authentication

# Create Pull Request on GitHub
# After merge, delete branch
git checkout main
git pull
git branch -d feature/add-authentication
```

### Common Branches

```bash
main          # Production-ready code
develop       # Development branch
feature/*     # New features
bugfix/*      # Bug fixes
hotfix/*      # Urgent production fixes
```

---

## Common Git Commands

### Daily Workflow

```bash
# Check status
git status

# See changes
git diff

# Add files
git add .                    # Add all
git add app.py              # Add specific file
git add models/             # Add directory

# Commit
git commit -m "Your message"

# Push
git push

# Pull latest changes
git pull
```

### Undo Changes

```bash
# Undo unstaged changes
git checkout -- file.py

# Unstage file
git reset HEAD file.py

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1

# Revert a commit
git revert <commit-hash>
```

### Branches

```bash
# List branches
git branch

# Create and switch
git checkout -b new-branch

# Switch branches
git checkout main

# Delete branch
git branch -d branch-name

# Force delete
git branch -D branch-name
```

### Remote Operations

```bash
# View remotes
git remote -v

# Add remote
git remote add origin URL

# Change remote URL
git remote set-url origin NEW_URL

# Remove remote
git remote remove origin
```

---

## GitHub Actions (CI/CD)

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest
    
    - name: Run tests
      run: pytest tests/ -v
    
    - name: Build Docker image
      run: docker build -t food-classifier:test .
```

---

## Adding a License

Choose a license for your project:

### MIT License (Most permissive)

Create `LICENSE`:
```
MIT License

Copyright (c) 2025 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Or use GitHub to add it: Add file → Create new file → Name it `LICENSE` → Choose template

---

## README Badges

Add badges to your README for professional look:

```markdown
# Food Classification API

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
[![Tests](https://github.com/YOUR_USERNAME/food-classification-api/workflows/Tests/badge.svg)](https://github.com/YOUR_USERNAME/food-classification-api/actions)
```

---

## Pre-commit Hooks (Optional)

Automatically format and check code before commits:

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml
cat > .pre-commit-config.yaml << 'EOF'
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
        args: ['--maxkb=10000']
  
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3.10
  
  - repo: https://github.com/PyCQA/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: ['--max-line-length=100']
EOF

# Install hooks
pre-commit install

# Now pre-commit runs automatically on git commit
```

---

## Protecting Main Branch

On GitHub:
1. Go to Settings → Branches
2. Add branch protection rule for `main`
3. Enable:
   - Require pull request reviews
   - Require status checks to pass
   - Require branches to be up to date

---

## Quick Setup Script

```bash
#!/bin/bash
# setup_git.sh - Quick Git setup

echo "Setting up Git repository..."

# Initialize
git init

# Add files
git add .

# Initial commit
git commit -m "Initial commit: Food Classification API"

# Prompt for GitHub username
read -p "Enter your GitHub username: " username
repo_name="food-classification-api"

# Add remote
git remote add origin "https://github.com/$username/$repo_name.git"

# Set main branch
git branch -M main

echo ""
echo "Setup complete!"
echo "Now create the repository on GitHub and run:"
echo "  git push -u origin main"
```

---

## Troubleshooting

### Large file error

```bash
# Error: file is over 100MB
# Solution: Use Git LFS
git lfs install
git lfs track "*.pth"
git add .gitattributes
git add models/best_model.pth
git commit --amend
git push --force
```

### Authentication error

```bash
# Use personal access token instead of password
# Generate at: https://github.com/settings/tokens
# Use token as password when prompted
```

### Merge conflicts

```bash
# Pull latest changes
git pull

# Fix conflicts in files
# Look for <<<<<<, ======, >>>>>>

# Mark as resolved
git add conflicted-file.py

# Complete merge
git commit
```

---

## Checklist Before First Push

- [ ] `.gitignore` configured
- [ ] `.gitattributes` set up
- [ ] Large files handled (Git LFS or excluded)
- [ ] README.md complete with setup instructions
- [ ] LICENSE file added
- [ ] Sensitive data removed (.env, API keys)
- [ ] Tested locally
- [ ] All tests pass
- [ ] Documentation up to date

---

## After Pushing

1. **Add repository description** on GitHub
2. **Add topics/tags**: machine-learning, pytorch, fastapi, docker, computer-vision
3. **Create releases** for versions
4. **Write good README** with demo images/GIFs
5. **Add to portfolio** with live demo link

Your repository is now ready to showcase! 🚀
