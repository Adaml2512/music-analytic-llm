# ScoreSense Deployment Guide

This guide provides multiple deployment options for deploying the ScoreSense music analysis system to the web.

## 📋 Pre-Deployment Checklist

### 1. Ensure Project Completeness

Make sure the following files and directories exist:
- ✅ `results/full_results.json` - Pre-analyzed results
- ✅ `results/music21_features_cache.json` - music21 cache (optional, will be auto-generated)
- ✅ `Themes/` directory - Music file database
- ✅ `.env` file (if using AI explanation feature) - Contains `OPENAI_API_KEY`

### 2. Check Dependencies

```bash
pip install -r requirements.txt
```

### 3. Test Local Run

```bash
python web_interface.py
```

Visit http://localhost:3000 to ensure everything works correctly.

---

## 🚀 Option 1: Using Render (Recommended - Free Tier Available)

Render provides a free tier, suitable for small to medium applications.

### Steps:

1. **Create `render.yaml` configuration file**:

```yaml
services:
  - type: web
    name: scoresense
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn web_interface:app --bind 0.0.0.0:$PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
      - key: OPENAI_API_KEY
        sync: false  # Set manually in Render dashboard
    disk:
      name: scoresense-data
      mountPath: /opt/render/project/src
      sizeGB: 10
```

2. **Create `Procfile`**:

```
web: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
```

3. **Update requirements.txt to add Gunicorn**:

```txt
gunicorn>=21.0.0
```

4. **Deploy on Render**:
   - Sign up/Login to [Render](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your Git repository
   - Render will automatically detect configuration and deploy

### Notes:
- Free tier has 512MB RAM limit, may need optimization
- Need persistent storage to save `results/` and `Themes/` directories
- Use Render Disk for data persistence

---

## 🚀 Option 2: Using Railway (Recommended - Simple and Easy)

Railway provides a modern deployment experience.

### Steps:

1. **Create `railway.json`**:

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

2. **Create `Procfile`**:

```
web: gunicorn web_interface:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
```

3. **Deploy on Railway**:
   - Visit [Railway](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will automatically detect and deploy

### Advantages:
- Automatic HTTPS
- Automatic deployment (Git push)
- Built-in persistent storage
- Simple and easy to use

---

## 🚀 Option 3: Using Fly.io (Containerized Deployment)

Fly.io provides global edge deployment.

### Steps:

1. **Create `Dockerfile`**:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads results

# Expose port
EXPOSE 8080

# Start command
CMD ["gunicorn", "web_interface:app", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "120"]
```

2. **Create `fly.toml`**:

```toml
app = "scoresense"
primary_region = "iad"

[build]

[env]
  PORT = "8080"

[http_service]
  internal_port = 8080
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]

[[vm]]
  memory_mb = 2048
  cpu_kind = "shared"
  cpus = 1
```

3. **Deploy**:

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

## 🚀 Option 4: Using DigitalOcean App Platform

### Steps:

1. **Create `.do/app.yaml`**:

```yaml
name: scoresense
services:
  - name: web
    github:
      repo: your-username/music-analytic-llm
      branch: main
    run_command: gunicorn web_interface:app --bind 0.0.0.0:8080 --workers 2 --timeout 120
    environment_slug: python
    instance_count: 1
    instance_size_slug: basic-xxs
    http_port: 8080
    routes:
      - path: /
    envs:
      - key: OPENAI_API_KEY
        scope: RUN_TIME
        value: ${OPENAI_API_KEY}
        type: SECRET
```

2. **Deploy on DigitalOcean**:
   - Visit [DigitalOcean App Platform](https://www.digitalocean.com/products/app-platform)
   - Connect GitHub repository
   - Select configuration and deploy

---

## 🚀 Option 5: VPS Deployment (Using Gunicorn + Nginx)

Suitable for scenarios requiring full control.

### Steps:

1. **Install dependencies on server**:

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv nginx -y

# Create application directory
mkdir -p /var/www/scoresense
cd /var/www/scoresense

# Clone repository
git clone https://github.com/your-username/music-analytic-llm.git .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

2. **Create Gunicorn service file**:

Create `/etc/systemd/system/scoresense.service`:

```ini
[Unit]
Description=ScoreSense Gunicorn daemon
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/scoresense
Environment="PATH=/var/www/scoresense/venv/bin"
ExecStart=/var/www/scoresense/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/var/www/scoresense/scoresense.sock \
    --timeout 120 \
    web_interface:app

[Install]
WantedBy=multi-user.target
```

3. **Configure Nginx**:

Create `/etc/nginx/sites-available/scoresense`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/scoresense/scoresense.sock;
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
    }

    location /static {
        alias /var/www/scoresense/static;
    }
}
```

4. **Enable services**:

```bash
# Enable Nginx configuration
sudo ln -s /etc/nginx/sites-available/scoresense /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Start Gunicorn service
sudo systemctl start scoresense
sudo systemctl enable scoresense
```

5. **Setup SSL (using Let's Encrypt)**:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 🐳 Option 6: Docker Containerized Deployment

### Create Dockerfile:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads results

# Expose port
EXPOSE 8080

# Start command
CMD ["gunicorn", "web_interface:app", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "120"]
```

### Create docker-compose.yml:

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8080:8080"
    volumes:
      - ./results:/app/results
      - ./Themes:/app/Themes
      - ./uploads:/app/uploads
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    restart: unless-stopped
```

### Deploy:

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f
```

---

## ⚙️ Production Environment Optimization

### 1. Update web_interface.py Production Configuration

Modify at the end of `web_interface.py`:

```python
if __name__ == '__main__':
    # Production environment uses environment variables
    import os
    port = int(os.environ.get('PORT', 3000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    app.run(debug=debug, host='0.0.0.0', port=port)
```

### 2. Add Environment Variable Configuration

Create `.env.example`:

```env
OPENAI_API_KEY=your_api_key_here
DEBUG=False
PORT=8080
```

### 3. Add .gitignore

Ensure `.gitignore` contains:

```
.env
__pycache__/
*.pyc
uploads/*
!uploads/.gitkeep
results/*.json
!results/.gitkeep
```

### 4. Performance Optimization Recommendations

- **Use Gunicorn**: Do not use Flask development server in production
- **Set appropriate workers**: `workers = (2 × CPU cores) + 1`
- **Enable caching**: Consider using Redis to cache analysis results
- **CDN**: Use CDN for static resources (Verovio already uses CDN)

---

## 🔒 Security Recommendations

1. **Environment Variables**: Never commit API keys to Git
2. **HTTPS**: Production environment must use HTTPS
3. **File Upload Limits**: 16MB limit is set, adjust as needed
4. **CORS**: Configure appropriate CORS policies if needed
5. **Rate Limiting**: Consider adding rate limiting to prevent abuse

---

## 📊 Monitoring and Maintenance

### Log Monitoring

```bash
# View application logs
journalctl -u scoresense -f  # systemd
docker-compose logs -f       # Docker
```

### Health Check

Add health check endpoint to `web_interface.py`:

```python
@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'analyzer_loaded': analyzer is not None
    })
```

---

## 🆘 Troubleshooting

### Common Issues:

1. **Insufficient Memory**:
   - Reduce Gunicorn workers
   - Optimize analysis cache

2. **Startup Failure**:
   - Check if `results/full_results.json` exists
   - Verify all dependencies are installed

3. **Analyzer Not Loaded**:
   - Ensure pre-analysis step was run
   - Check if file paths are correct

---

## 📝 Recommended Solutions Summary

| Solution | Difficulty | Cost | Suitable For |
|----------|-----------|------|---------------|
| Render | ⭐⭐ | Free/Paid | Quick deployment, small-medium apps |
| Railway | ⭐ | Free/Paid | Simplest, recommended for beginners |
| Fly.io | ⭐⭐⭐ | Free/Paid | Need global edge deployment |
| DigitalOcean | ⭐⭐ | Paid | Need more control |
| VPS | ⭐⭐⭐⭐ | Paid | Full control, suitable for large apps |
| Docker | ⭐⭐⭐ | Free/Paid | Containerized, flexible deployment |

**Recommended Order**:
1. **Railway** - Simplest and fastest
2. **Render** - Free tier friendly
3. **Fly.io** - Containerized, modern
4. **VPS** - Full control

---

## 🎯 Quick Start (Railway Example)

```bash
# 1. Install Railway CLI
npm i -g @railway/cli

# 2. Login
railway login

# 3. Initialize project
railway init

# 4. Deploy
railway up
```

It's that simple! 🚀
