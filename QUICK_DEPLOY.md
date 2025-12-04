# 🚀 Quick Deployment Guide

## Easiest Method: Railway (Recommended)

### 1. Preparation
Make sure your code is pushed to GitHub.

### 2. Deploy
1. Visit [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repository
4. Railway will automatically detect configuration and deploy

### 3. Set Environment Variables
In Railway dashboard, set:
- `OPENAI_API_KEY` (if using AI explanation feature)

### Done! 🎉

---

## Test Locally with Docker

```bash
# Build image
docker build -t scoresense .

# Run container
docker run -p 8080:8080 \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/Themes:/app/Themes \
  -e OPENAI_API_KEY=your_key \
  scoresense
```

Or use docker-compose:

```bash
# Copy .env.example to .env and fill in configuration
cp .env.example .env

# Start
docker-compose up -d

# View logs
docker-compose logs -f
```

---

## Using Render

1. Visit [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect GitHub repository
4. Render will automatically use `render.yaml` configuration

---

## Using Fly.io

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Deploy
fly launch
fly deploy
```

---

## Check Deployment Status

Visit the `/health` endpoint to check application status:
```
https://your-app-url.com/health
```

Should return:
```json
{
  "status": "healthy",
  "analyzer_loaded": true,
  "total_files": 1234
}
```

---

## Troubleshooting

### Issue: Analyzer not loaded
**Solution**: Make sure `results/full_results.json` file exists and is pushed to repository.

### Issue: Insufficient memory
**Solution**: Reduce Gunicorn workers (change `--workers 2` to `--workers 1` in Procfile)

### Issue: Startup failure
**Solution**: Check logs, ensure all dependencies are correctly installed.

---

## Need Help?

See the complete [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions.
