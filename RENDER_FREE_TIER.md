# 🆓 Render Free Tier Deployment Guide

This guide is specifically for deploying on Render's **free tier** without persistent disks.

## ⚠️ Critical Requirements

**IMPORTANT**: For the program to work when users upload files, you **MUST** include:

1. ✅ `results/full_results.json` - Pre-analyzed database features
2. ✅ `Themes/` folder - Original theme files (required for segment alignment)

**Why Themes folder is needed**: When comparing uploaded files, the program reads original theme files from `Themes/` for segment-based similarity analysis. Without it, segment alignment will fail.

See [THEMES_REQUIREMENT.md](./THEMES_REQUIREMENT.md) for detailed explanation.

## 🎯 Solution: Include Data in Git Repository

Since free tier doesn't support persistent disks, we'll include the data files directly in your Git repository.

## 📋 Pre-Deployment Steps

### Option 1: Include Data in Repository (Recommended if files < 500MB total)

1. **Check file sizes**:
```bash
# Check results file
ls -lh results/full_results.json

# Check Themes folder size
du -sh Themes/
```

2. **If files are reasonable size (< 500MB total)**:
   - ✅ Commit `results/full_results.json` to your repository
   - ✅ Commit `Themes/` folder to your repository
   - ✅ Add to Git: 
     ```bash
     git add results/full_results.json
     git add Themes/
     git commit -m "Add analysis results and Themes folder for deployment"
     git push
     ```

**Note**: Make sure `Themes/` is NOT in `.gitignore` (it's commented out by default).

3. **Update .gitignore** (if needed):
   Make sure `results/full_results.json` is NOT ignored:
```gitignore
# Keep full_results.json for deployment
!results/full_results.json

# But ignore other result files
results/*.json
!results/full_results.json
```

### Option 2: Use GitHub Releases (For Large Files)

If `full_results.json` is too large for Git:

1. **Create a GitHub Release**:
   - Go to your repository on GitHub
   - Click "Releases" → "Create a new release"
   - Upload `full_results.json` as an asset
   - Tag it (e.g., `v1.0.0-data`)

2. **Download during build**:
   We'll modify the build process to download it automatically.

### Option 3: Use External Storage (S3, etc.)

Store data in external storage and download during startup.

## 🔧 Configuration for Free Tier

### Update render.yaml

```yaml
services:
  - type: web
    name: scoresense
    env: python
    buildCommand: |
      pip install -r requirements.txt
      # Optionally download data if using GitHub Releases
      # wget https://github.com/your-username/music-analytic-llm/releases/download/v1.0.0-data/full_results.json -O results/full_results.json || true
    startCommand: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
      - key: OPENAI_API_KEY
        sync: false
    # Remove disk section for free tier
```

### Update Procfile for Free Tier

```bash
web: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
```

**Note**: Reduced to 1 worker for free tier (512MB RAM limit)

## 📝 Modified Deployment Steps

### 1. Prepare Repository

```bash
# Ensure results file is in repository
git add results/full_results.json
git commit -m "Add analysis results"
git push
```

### 2. Deploy on Render

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect GitHub repository
4. **Important**: Render will auto-detect `render.yaml`
5. **No disk setup needed** - data is in repository

### 3. Environment Variables

Set in Render dashboard:
- `OPENAI_API_KEY` (if using AI features)

### 4. Deploy!

That's it! The data file will be included in the build.

## 🔄 Alternative: Download on Startup

If you prefer to download data on startup instead of including in Git:

### Create download script

Create `scripts/download_data.py`:

```python
#!/usr/bin/env python3
"""Download analysis results if not present."""
import os
import requests
from pathlib import Path

def download_data():
    """Download full_results.json from GitHub Releases."""
    results_file = Path("results/full_results.json")
    
    if results_file.exists():
        print("✅ results/full_results.json already exists")
        return
    
    # GitHub Releases URL
    url = os.environ.get(
        'RESULTS_DATA_URL',
        'https://github.com/your-username/music-analytic-llm/releases/download/v1.0.0-data/full_results.json'
    )
    
    print(f"📥 Downloading data from {url}...")
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        
        results_file.parent.mkdir(parents=True, exist_ok=True)
        results_file.write_bytes(response.content)
        print(f"✅ Downloaded {len(response.content)} bytes to {results_file}")
    except Exception as e:
        print(f"❌ Error downloading data: {e}")
        raise

if __name__ == '__main__':
    download_data()
```

### Update web_interface.py

Add at the top of `load_analyzer()`:

```python
def load_analyzer():
    """Load the music analyzer with all analyzed files using music21 for fair comparison."""
    global analyzer, m21_config
    
    # Download data if not present (for free tier deployments)
    results_file = Path("results/full_results.json")
    if not results_file.exists():
        print("📥 Data file not found, attempting to download...")
        try:
            from scripts.download_data import download_data
            download_data()
        except Exception as e:
            print(f"⚠️  Could not download data: {e}")
            print("   Please ensure results/full_results.json exists")
    
    # ... rest of function
```

### Update requirements.txt

Add if using download script:
```txt
requests>=2.28.0
```

## 🎯 Recommended Approach for Free Tier

### Best Option: Include in Git (if < 50MB)

**Pros**:
- ✅ Simplest solution
- ✅ No external dependencies
- ✅ Works immediately
- ✅ Version controlled

**Cons**:
- ❌ Increases repository size
- ❌ Slower Git operations if file is large

**Steps**:
1. Check file size: `ls -lh results/full_results.json`
2. If < 50MB, commit to Git
3. Deploy normally on Render
4. Data will be included automatically

### Alternative: GitHub Releases (if > 50MB)

**Pros**:
- ✅ Keeps repository small
- ✅ Easy to update data
- ✅ No Git LFS needed

**Cons**:
- ❌ Requires download script
- ❌ Slightly slower first startup

**Steps**:
1. Upload `full_results.json` to GitHub Releases
2. Use download script approach above
3. Set `RESULTS_DATA_URL` environment variable

## ⚙️ Optimize for Free Tier

### 1. Reduce Workers

In `Procfile`:
```
web: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
```

### 2. Optimize Data File

If `full_results.json` is very large, consider:

**Option A: Create a smaller subset**
```python
# Create a script to extract top N files
import json
from pathlib import Path

# Load full results
with open('results/full_results.json') as f:
    data = json.load(f)

# Keep only first 1000 files (or your preferred subset)
data['features'] = data['features'][:1000]

# Save subset
with open('results/full_results_subset.json', 'w') as f:
    json.dump(data, f)
```

Then update `web_interface.py` to use subset:
```python
results_file = Path("results/full_results_subset.json")
```

**Option B: Compress the file**
- Use gzip compression
- Decompress on startup

### 3. Memory Optimization

For free tier (512MB RAM):
- Use 1 worker only
- Consider reducing number of files in database
- Disable music21 cache if not needed

## 📊 File Size Guidelines

| File Size | Recommended Approach |
|-----------|---------------------|
| < 10MB | ✅ Include in Git |
| 10-50MB | ✅ Include in Git (acceptable) |
| 50-100MB | ⚠️ Consider GitHub Releases |
| 100-500MB | ⚠️ Include in Git (acceptable, but slow) |
| > 500MB | ❌ Use subset, Git LFS, or external storage |

**Total Size Consideration**:
- `results/full_results.json`: Usually 10-100MB
- `Themes/` folder: Can be 100MB-1GB+
- **Total**: Keep under 500MB for smooth Git operations

## 🚀 Quick Start (Free Tier)

1. **Check your file sizes**:
```bash
# Check results file
du -h results/full_results.json

# Check Themes folder
du -sh Themes/
```

2. **If total < 500MB, commit to Git**:
```bash
# Add both required files
git add results/full_results.json
git add Themes/

# Verify Themes is not ignored
git check-ignore Themes/  # Should return nothing

# Commit and push
git commit -m "Add results and Themes folder for deployment"
git push
```

3. **Verify in repository**:
   - Check GitHub to ensure `Themes/` folder is included
   - Verify `results/full_results.json` is present

3. **Deploy on Render**:
   - Connect repository
   - Render auto-detects configuration
   - No disk setup needed!

4. **Verify**:
   - Check `/health` endpoint
   - Should show `analyzer_loaded: true`

## 🐛 Troubleshooting Free Tier

### Issue: "Out of memory"

**Solution**:
- Reduce to 1 worker in Procfile
- Use data subset instead of full dataset
- Optimize analysis cache

### Issue: "Build timeout"

**Solution**:
- Pre-compress data file
- Use smaller data subset
- Download data on startup instead of during build

### Issue: "File not found"

**Solution**:
- Verify `results/full_results.json` is in Git
- Check file path in code
- Use absolute paths if needed

## 📝 Free Tier Limitations

- **512MB RAM** - Limited memory
- **No persistent disk** - Data must be in repository or downloaded
- **Auto-sleep** - Service sleeps after 15 min inactivity
- **No custom domain** - Must use `.onrender.com` domain

## ✅ Free Tier Checklist

- [ ] Data file committed to Git OR download script ready
- [ ] Procfile uses 1 worker
- [ ] render.yaml configured (no disk section)
- [ ] Environment variables set
- [ ] Tested locally with same configuration
- [ ] Health check returns `analyzer_loaded: true`

---

**You're ready to deploy on free tier! 🎉**

