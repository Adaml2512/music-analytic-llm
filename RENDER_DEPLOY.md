# 🚀 Render Deployment Guide

Step-by-step guide to deploy ScoreSense on Render.

## 📋 Prerequisites

Before deploying, ensure you have:

- ✅ GitHub account with your code pushed to a repository
- ✅ `results/full_results.json` file in your repository (or plan to upload it after deployment)
- ✅ Render account (sign up at [render.com](https://render.com) - free tier available)

## 🎯 Quick Deploy Steps

### 1. Prepare Your Repository

Make sure these files are in your repository:
- ✅ `render.yaml` - Render configuration
- ✅ `Procfile` - Process configuration
- ✅ `requirements.txt` - Python dependencies (includes gunicorn)
- ✅ `web_interface.py` - Main application file
- ✅ `templates/index.html` - Frontend template
- ✅ `results/full_results.json` - Pre-analyzed data (important!)

### 2. Create Render Account

1. Go to [render.com](https://render.com)
2. Sign up with GitHub (recommended for easy repo connection)
3. Verify your email if required

### 3. Deploy from GitHub

1. **Click "New +"** in the Render dashboard
2. **Select "Web Service"**
3. **Connect your GitHub repository**:
   - If not connected, click "Connect GitHub" and authorize Render
   - Select your repository: `music-analytic-llm`
4. **Render will auto-detect configuration** from `render.yaml`
5. **Review settings**:
   - **Name**: `scoresense` (or your preferred name)
   - **Region**: Choose closest to your users
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave empty (or `.` if needed)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt` (auto-detected)
   - **Start Command**: `gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120` (auto-detected)

### 4. Configure Environment Variables

In the Render dashboard, go to **Environment** tab and add:

- **OPENAI_API_KEY**: Your OpenAI API key (if using AI explanation feature)
  - Get it from: https://platform.openai.com/api-keys
  - Click "Add Environment Variable"
  - Key: `OPENAI_API_KEY`
  - Value: `sk-...` (your actual key)

### 5. Set Up Persistent Disk (Important!)

Your app needs persistent storage for:
- `results/` directory (analysis cache)
- `Themes/` directory (music database)

**Steps**:
1. In Render dashboard, go to **Disks** tab
2. Click **"Create Disk"**
3. Configure:
   - **Name**: `scoresense-data`
   - **Mount Path**: `/opt/render/project/src`
   - **Size**: `10 GB` (adjust based on your data size)
4. Click **"Create Disk"**

**After disk is created**:
1. Go to your service settings
2. Under **Disks**, attach the `scoresense-data` disk
3. The mount path should match: `/opt/render/project/src`

### 6. Upload Data Files

After first deployment, you need to upload your data:

**Option A: Using Render Shell** (Recommended)
1. In Render dashboard, click **"Shell"** tab
2. Run these commands:
```bash
# Navigate to project directory
cd /opt/render/project/src

# Create directories if they don't exist
mkdir -p results Themes

# Upload results file (use scp or upload via dashboard)
# If you have results/full_results.json locally:
# You can use the Render dashboard file upload feature
```

**Option B: Using Git** (If files are small enough)
1. Ensure `results/full_results.json` is in your repository
2. Push to GitHub
3. Render will automatically redeploy

**Option C: Using Render API** (Advanced)
- Use Render's API to upload files programmatically

### 7. Deploy!

1. Click **"Create Web Service"** or **"Save Changes"**
2. Render will:
   - Clone your repository
   - Install dependencies
   - Build your application
   - Start the service
3. Wait for deployment to complete (usually 2-5 minutes)
4. Your app will be live at: `https://scoresense.onrender.com` (or your custom domain)

## 🔧 Configuration Details

### render.yaml

The `render.yaml` file configures:
- **Service type**: Web service
- **Python version**: 3.11
- **Port**: Auto-assigned by Render (uses `$PORT` environment variable)
- **Workers**: 2 (adjust based on your plan)
- **Timeout**: 120 seconds (for long-running analysis)

### Procfile

The `Procfile` specifies the start command:
```
web: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
```

## 📊 Monitoring Your Deployment

### Health Check

Visit: `https://your-app.onrender.com/health`

Should return:
```json
{
  "status": "healthy",
  "analyzer_loaded": true,
  "total_files": 1234
}
```

### View Logs

1. In Render dashboard, go to **"Logs"** tab
2. Real-time logs will show:
   - Application startup
   - Request logs
   - Error messages
   - Analysis progress

### Common Log Messages

- ✅ `✅ Analyzer loaded successfully` - Everything is working
- ⚠️ `❌ Failed to load analyzer` - Check if `results/full_results.json` exists
- 🔄 `🔄 Loading analyzer on startup...` - Normal startup process

## 🐛 Troubleshooting

### Issue: "Analyzer not loaded"

**Symptoms**: Health check shows `analyzer_loaded: false`

**Solutions**:
1. Check if `results/full_results.json` exists in your disk
2. Verify disk is mounted correctly
3. Check file permissions
4. Review logs for specific error messages

### Issue: "Out of memory"

**Symptoms**: Service crashes or becomes unresponsive

**Solutions**:
1. Reduce workers in `Procfile`: Change `--workers 2` to `--workers 1`
2. Upgrade to a paid plan with more RAM
3. Optimize your analysis cache

### Issue: "Timeout errors"

**Symptoms**: Requests timeout after 30 seconds

**Solutions**:
1. Increase timeout in `Procfile`: Change `--timeout 120` to `--timeout 300`
2. Optimize analysis performance
3. Consider using background jobs for long-running analysis

### Issue: "Disk not persisting data"

**Symptoms**: Data disappears after redeployment

**Solutions**:
1. Verify disk is attached to your service
2. Check mount path matches: `/opt/render/project/src`
3. Ensure you're writing to the mounted disk, not ephemeral storage

## 💰 Render Pricing

### Free Tier
- **512 MB RAM** - May need optimization
- **0.1 CPU** - Limited processing power
- **Persistent Disk** - Available (separate pricing)
- **Auto-sleep** - Service sleeps after 15 minutes of inactivity
- **Custom domain** - Not available

### Starter Plan ($7/month)
- **512 MB RAM**
- **0.5 CPU**
- **No auto-sleep**
- **Custom domain** - Available

### Standard Plan ($25/month)
- **2 GB RAM**
- **1 CPU**
- **Better performance**
- **Custom domain** - Available

## 🚀 Post-Deployment

### Custom Domain (Paid Plans)

1. Go to **Settings** → **Custom Domains**
2. Add your domain
3. Follow DNS configuration instructions
4. Render provides SSL automatically

### Environment Variables

Add any additional environment variables in **Environment** tab:
- `DEBUG=False` (production)
- `PORT=10000` (auto-set by Render)

### Auto-Deploy

Render automatically deploys when you push to your connected branch:
- Push to `main` → Auto-deploy
- Push to other branches → Manual deploy option

## 📝 Checklist

Before going live, verify:

- [ ] Service is running (green status)
- [ ] Health check returns `healthy`
- [ ] Analyzer is loaded (`analyzer_loaded: true`)
- [ ] Persistent disk is attached
- [ ] Data files are uploaded
- [ ] Environment variables are set
- [ ] Custom domain configured (if using)
- [ ] SSL certificate is active (automatic)

## 🎉 You're Live!

Your ScoreSense application should now be accessible at:
```
https://your-service-name.onrender.com
```

Test it by:
1. Visiting the URL
2. Uploading a `.thm` file
3. Checking if similar pieces are found

## 📞 Need Help?

- **Render Docs**: https://render.com/docs
- **Render Support**: support@render.com
- **Render Community**: https://community.render.com

---

**Happy Deploying! 🚀**

