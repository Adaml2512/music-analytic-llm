# ✅ Render Deployment Checklist

Use this checklist to ensure a smooth deployment on Render.

## Pre-Deployment

### Repository Setup
- [ ] Code is pushed to GitHub
- [ ] `render.yaml` exists in repository root
- [ ] `Procfile` exists in repository root
- [ ] `requirements.txt` includes `gunicorn>=21.0.0`
- [ ] `results/full_results.json` is ready (or plan to upload after deployment)

### File Verification
- [ ] `web_interface.py` is in repository
- [ ] `templates/index.html` is in repository
- [ ] `src/` directory with all core modules is in repository
- [ ] All Python dependencies are in `requirements.txt`

## Render Account Setup

- [ ] Created Render account at [render.com](https://render.com)
- [ ] Connected GitHub account to Render
- [ ] Authorized Render to access repositories

## Deployment Steps

### 1. Create Web Service
- [ ] Clicked "New +" → "Web Service"
- [ ] Selected repository: `music-analytic-llm`
- [ ] Service name set: `scoresense` (or your choice)
- [ ] Region selected (closest to users)
- [ ] Branch selected: `main` (or your default branch)

### 2. Configuration
- [ ] Build command: `pip install -r requirements.txt` (auto-detected)
- [ ] Start command: `gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120` (auto-detected)
- [ ] Python version: 3.11 (auto-detected from render.yaml)

### 3. Environment Variables
- [ ] Added `OPENAI_API_KEY` (if using AI features)
  - Key: `OPENAI_API_KEY`
  - Value: Your OpenAI API key

### 4. Persistent Disk
- [ ] Created disk: `scoresense-data`
- [ ] Disk size: 10 GB (adjust based on data size)
- [ ] Mount path: `/opt/render/project/src`
- [ ] Disk attached to web service

### 5. Data Upload
- [ ] Uploaded `results/full_results.json` to disk
- [ ] Verified file is in `/opt/render/project/src/results/`
- [ ] (Optional) Uploaded `Themes/` directory if needed

## Post-Deployment Verification

### Service Status
- [ ] Service shows "Live" status (green)
- [ ] No build errors in logs
- [ ] Application starts successfully

### Health Check
- [ ] Visit: `https://your-service.onrender.com/health`
- [ ] Returns: `{"status": "healthy", "analyzer_loaded": true, ...}`
- [ ] `analyzer_loaded` is `true`

### Functional Testing
- [ ] Can access main page
- [ ] Can upload a `.thm` file
- [ ] Analysis completes successfully
- [ ] Similar pieces are displayed
- [ ] Scores render correctly (Verovio working)

## Performance Optimization (Optional)

### For Free Tier
- [ ] Reduced workers to `1` in Procfile (if memory issues)
- [ ] Optimized analysis cache
- [ ] Consider upgrading if performance is poor

### For Paid Plans
- [ ] Set appropriate worker count: `(2 × CPU cores) + 1`
- [ ] Configured custom domain (if needed)
- [ ] Set up monitoring/alerts

## Troubleshooting

If issues occur, check:
- [ ] Logs for error messages
- [ ] Disk is properly mounted
- [ ] Environment variables are set correctly
- [ ] `results/full_results.json` exists and is accessible
- [ ] File permissions are correct

## Final Steps

- [ ] Bookmarked your Render dashboard
- [ ] Saved your service URL
- [ ] (Optional) Configured custom domain
- [ ] (Optional) Set up auto-deploy notifications
- [ ] Tested with real users

---

## Quick Reference

**Service URL**: `https://your-service-name.onrender.com`

**Health Check**: `https://your-service-name.onrender.com/health`

**Logs**: Render Dashboard → Your Service → Logs tab

**Shell Access**: Render Dashboard → Your Service → Shell tab

---

**Deployment Complete! 🎉**

