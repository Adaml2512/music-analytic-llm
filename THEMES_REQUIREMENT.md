# 📁 Themes Folder Requirement for Deployment

## ⚠️ Important: Themes Folder Must Be Included

When a user uploads a Kern file, the program **requires access to the original theme files** in the `Themes/` folder for comprehensive similarity analysis.

## 🔍 Why Themes Folder is Needed

### What Happens When User Uploads a File:

1. **User uploads** a `.thm` file
2. **File is saved** to `uploads/` directory
3. **File is analyzed** using music21 parser
4. **Similarity comparison** is performed against database files

### The Problem:

During similarity analysis, the `ComprehensiveSimilarityAnalyzer` performs **segment-based alignment**, which requires:

- ✅ **Uploaded file**: Available in `uploads/` (no problem)
- ❌ **Database files**: Need to read from `Themes/` folder (must exist!)

### Code Reference:

In `src/core/comprehensive_similarity.py` (lines 127-128):
```python
segments1 = self._get_cached_segments(features1.file_path)  # Uploaded file
segments2 = self._get_cached_segments(features2.file_path)  # Database file from Themes/
```

The `_get_cached_segments()` method calls `segment_extractor.extract_theme_segments()`, which **reads the original file from disk**.

## ✅ Solution: Include Themes Folder in Git

### Option 1: Include Entire Themes Folder (If Small Enough)

**Check size**:
```bash
du -sh Themes/
```

**If < 500MB** (GitHub limit for free accounts):
```bash
# Add to Git
git add Themes/
git commit -m "Add Themes folder for deployment"
git push
```

**Pros**:
- ✅ Works immediately
- ✅ No additional setup needed
- ✅ All files available

**Cons**:
- ❌ Increases repository size
- ❌ Slower Git operations
- ❌ May hit GitHub size limits

### Option 2: Include Only Necessary Files

If Themes folder is too large, you can:

1. **Create a subset** of most important files
2. **Include only those** in Git
3. **Update file paths** in `results/full_results.json` to match

**Script to create subset**:
```python
# create_subset.py
import shutil
from pathlib import Path

# Keep only first 1000 files (or your selection criteria)
themes_dir = Path("Themes")
subset_dir = Path("Themes_subset")

# Copy subset of files
# ... your selection logic ...
```

### Option 3: Use Git LFS (For Large Files)

If Themes folder is > 100MB:

1. **Install Git LFS**:
```bash
git lfs install
```

2. **Track .thm files**:
```bash
git lfs track "Themes/**/*.thm"
git add .gitattributes
git add Themes/
git commit -m "Add Themes with Git LFS"
git push
```

**Note**: Render free tier may not support Git LFS well. Consider paid tier or alternative.

## 🚀 Deployment Configuration

### For Render Free Tier:

1. **Ensure Themes/ is in Git**:
```bash
git add Themes/
git commit -m "Add Themes folder"
git push
```

2. **Verify in render.yaml**:
```yaml
# No special configuration needed
# Themes/ will be included automatically in build
```

3. **Check file paths**:
   - Ensure `results/full_results.json` contains correct paths
   - Paths should be relative: `Themes/a/a1.thm`
   - Or absolute: `/opt/render/project/src/Themes/a/a1.thm`

### Update .gitignore

Make sure Themes is NOT ignored:
```gitignore
# Don't ignore Themes (needed for deployment)
# Themes/
```

## 🧪 Testing Before Deployment

### Test Locally:

1. **Simulate deployment structure**:
```bash
# Create test directory
mkdir test_deploy
cd test_deploy

# Copy necessary files
cp -r ../src .
cp -r ../Themes .
cp -r ../results .
cp web_interface.py .
cp requirements.txt .

# Test
python web_interface.py
```

2. **Upload a test file**:
   - Use the web interface
   - Upload a `.thm` file
   - Check if similarity analysis works

3. **Check logs**:
   - Look for file path errors
   - Verify segments are extracted successfully

## 🔧 Troubleshooting

### Error: "File not found" or "Could not extract segments"

**Cause**: Themes folder not accessible or file paths incorrect

**Solution**:
1. Verify Themes/ is in Git repository
2. Check file paths in `results/full_results.json`
3. Ensure paths are relative to project root
4. Check Render build logs for file structure

### Error: "Segment extraction failed"

**Cause**: Original theme file cannot be read

**Solution**:
1. Verify file exists at path specified in `features.file_path`
2. Check file permissions
3. Ensure file is not corrupted
4. Check if file path is absolute vs relative

### Error: "Out of memory" during similarity analysis

**Cause**: Too many files or large Themes folder

**Solution**:
1. Reduce number of files in database
2. Use smaller subset of Themes
3. Optimize segment extraction (reduce segment length)
4. Consider paid tier with more RAM

## 📊 File Size Guidelines

| Themes Size | Recommendation |
|-------------|----------------|
| < 100MB | ✅ Include in Git (easy) |
| 100-500MB | ⚠️ Include in Git (acceptable, but slow) |
| 500MB-1GB | ⚠️ Use Git LFS or subset |
| > 1GB | ❌ Use subset or external storage |

## ✅ Deployment Checklist

Before deploying, verify:

- [ ] `Themes/` folder is in Git repository
- [ ] `results/full_results.json` contains correct file paths
- [ ] File paths are relative (e.g., `Themes/a/a1.thm`)
- [ ] Tested locally with same file structure
- [ ] No file path errors in logs
- [ ] Segment extraction works for sample files

## 🎯 Quick Fix: If Themes is Too Large

If you can't include entire Themes folder:

1. **Create minimal subset** (e.g., 100-500 most important files)
2. **Update `results/full_results.json`** to only include those files
3. **Include subset in Git**:
```bash
git add Themes_subset/
git commit -m "Add Themes subset for deployment"
```

4. **Update code** to use subset:
```python
# In web_interface.py or config
THEMES_DIR = Path("Themes_subset")  # Instead of "Themes"
```

## 📝 Summary

**Critical Requirement**: 
- ✅ `Themes/` folder **MUST** be included in deployment
- ✅ File paths in `results/full_results.json` must be correct
- ✅ Program needs to read original files for segment alignment

**Without Themes folder**:
- ❌ Spatial similarity will work (uses pre-computed features)
- ❌ Segment alignment will fail (needs original files)
- ❌ Comprehensive analysis will be incomplete

**With Themes folder**:
- ✅ All similarity metrics work correctly
- ✅ Segment alignment works
- ✅ Full comprehensive analysis available

---

**Bottom Line**: Include `Themes/` folder in your Git repository for deployment to work correctly! 🎵

