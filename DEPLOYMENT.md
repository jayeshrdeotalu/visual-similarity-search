# Production Deployment Guide

## Overview

This guide covers deploying the Visual Search Service to production environments including Docker, cloud platforms, and on-premises servers.

---

## 1. Docker Deployment

### Build Docker Image

```bash
docker build -t visual-search:latest .
docker tag visual-search:latest visual-search:1.0.0
```

### Push to Registry (DockerHub)

```bash
docker login
docker tag visual-search:latest myusername/visual-search:latest
docker push myusername/visual-search:latest
```

### Run Container

```bash
docker run -d \
  --name visual-search \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -e DEBUG=False \
  -e CLIP_MODEL_NAME=ViT-B/32 \
  visual-search:latest
```

### Docker Compose (Development & Production)

```bash
# Development
docker-compose -f docker-compose.yml up

# Production (with overrides)
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

Create `docker-compose.prod.yml`:
```yaml
version: '3.8'

services:
  visual-search:
    environment:
      DEBUG: 'False'
    command: gunicorn app.main:app --config gunicorn_config.py
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

---

## 2. Cloud Deployment

### AWS (ECS + Fargate)

1. **Create ECR Repository**
```bash
aws ecr create-repository --repository-name visual-search --region us-east-1
```

2. **Push Image**
```bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag visual-search:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/visual-search:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/visual-search:latest
```

3. **Create ECS Task Definition**
```json
{
  "family": "visual-search",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "containerDefinitions": [
    {
      "name": "visual-search",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/visual-search:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/visual-search",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run

```bash
# Deploy
gcloud run deploy visual-search \
  --image gcr.io/project-id/visual-search:latest \
  --platform managed \
  --region us-central1 \
  --memory 4G \
  --cpu 2 \
  --allow-unauthenticated
```

### Azure Container Instances

```bash
az container create \
  --resource-group myResourceGroup \
  --name visual-search \
  --image myregistry.azurecr.io/visual-search:latest \
  --cpu 2 \
  --memory 4 \
  --ports 8000
```

---

## 3. Kubernetes Deployment

Create `k8s-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: visual-search
spec:
  replicas: 3
  selector:
    matchLabels:
      app: visual-search
  template:
    metadata:
      labels:
        app: visual-search
    spec:
      containers:
      - name: visual-search
        image: visual-search:latest
        imagePullPolicy: Always
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 20
          periodSeconds: 5
        env:
        - name: DEBUG
          value: "False"
        volumeMounts:
        - name: data
          mountPath: /app/data
      volumes:
      - name: data
        persistentVolumeClaim:
          claimName: visual-search-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: visual-search-service
spec:
  selector:
    app: visual-search
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: visual-search-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 50Gi
```

Deploy:
```bash
kubectl apply -f k8s-deployment.yaml
```

---

## 4. Linux Server Deployment

### Prerequisites

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3.10 python3-pip python3-venv nginx supervisor

# RHEL/CentOS
sudo yum install python3.10 python3-pip nginx supervisor
```

### Setup

```bash
# Clone repository
git clone <repo-url> /opt/visual-search
cd /opt/visual-search

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Create app user
sudo useradd -m -s /bin/bash visual-search
sudo chown -R visual-search:visual-search /opt/visual-search
```

### Configure Supervisor

Create `/etc/supervisor/conf.d/visual-search.conf`:

```ini
[program:visual-search]
command=/opt/visual-search/venv/bin/gunicorn app.main:app --config /opt/visual-search/gunicorn_config.py
directory=/opt/visual-search
user=visual-search
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/visual-search/gunicorn.log
environment=PATH="/opt/visual-search/venv/bin",DEBUG="False"
```

### Configure Nginx

Create `/etc/nginx/sites-available/visual-search`:

```nginx
upstream visual_search {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name example.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name example.com;
    
    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000;includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    
    # Logging
    access_log /var/log/nginx/visual-search-access.log;
    error_log /var/log/nginx/visual-search-error.log;
    
    # Proxy settings
    location / {
        proxy_pass http://visual_search;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Limit upload size
    client_max_body_size 50M;
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/visual-search /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Start Services

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start visual-search

# Check status
sudo supervisorctl status visual-search
```

---

## 5. SSL/TLS Setup

### Let's Encrypt (Free)

```bash
sudo apt-get install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot certonly --standalone -d example.com -d www.example.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### Self-signed (Development)

```bash
openssl req -x509 -newkey rsa:4096 -nodes \
  -out cert.pem -keyout key.pem -days 365
```

---

## 6. Monitoring & Logging

### Application Logging

Logs are sent to stdout/stderr. Configure:
- **Docker**: Use logging drivers (awslogs, splunk, etc.)
- **Kubernetes**: Use log aggregators (ELK, Datadog, etc.)
- **Linux**: Use journalctl or syslog

```bash
# View logs
sudo journalctl -u supervisor -f
docker logs -f visual-search
kubectl logs -f deployment/visual-search
```

### Health Monitoring

```bash
# Health endpoint
curl https://example.com/health

# Metrics
curl https://example.com/api/v1/index/stats
```

### Performance Monitoring

```bash
# Monitor processes
watch -n 1 'ps aux | grep gunicorn'

# Monitor ports
netstat -tulpn | grep 8000

# Monitor resources
top
vmstat 1
```

---

## 7. Backup & Recovery

### Regular Backups

```bash
# Backup FAISS index
tar -czf visual-search-backup-$(date +%Y%m%d).tar.gz data/

# Upload to S3
aws s3 cp visual-search-backup-*.tar.gz s3://my-bucket/backups/
```

### Automated Backup (Cron)

```bash
# Create backup script
cat > /opt/visual-search/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/mnt/backups/visual-search"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/backup-$(date +%Y%m%d-%H%M%S).tar.gz /opt/visual-search/data/
# Keep last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete
EOF

chmod +x /opt/visual-search/backup.sh

# Add to crontab
0 2 * * * /opt/visual-search/backup.sh
```

### Restore from Backup

```bash
cd /opt/visual-search
tar -xzf visual-search-backup-*.tar.gz
sudo supervisorctl restart visual-search
```

---

## 8. Scaling

### Horizontal Scaling

1. **Load Balancer**: Use Nginx, HAProxy, or cloud LB
2. **Multiple Instances**: Run multiple containers/processes
3. **Shared Storage**: Mount NFS or use cloud storage for data

### Vertical Scaling

```bash
# Increase resources
docker update --cpus 4 --memory 8g visual-search

# Increase workers in gunicorn_config.py
workers = 8
```

### Auto-scaling (Kubernetes)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: visual-search-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: visual-search
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 9. Maintenance

### Regular Updates

```bash
# Update base image
docker pull python:3.10-slim
docker build -t visual-search:latest .

# Update dependencies (monthly)
pip install --upgrade -r requirements.txt
```

### Database Cleanup

```python
# Remove old index files
import os
from pathlib import Path

data_dir = Path("./data")
for f in data_dir.glob("*.faiss*"):
    if f.stat().st_mtime < time.time() - 30*24*3600:  # Older than 30 days
        f.unlink()
```

---

## 10. Troubleshooting

### High CPU Usage

1. Check number of workers: `ps aux | grep gunicorn`
2. Reduce batch size in config
3. Enable CUDA if available

### High Memory Usage

1. Check model size (CLIP: ~700MB)
2. Monitor FAISS index size
3. Enable garbage collection

### Slow Requests

1. Check network latency
2. Monitor disk I/O
3. Check FAISS index fragmentation

### Connection Timeouts

```nginx
proxy_connect_timeout 120s;
proxy_send_timeout 120s;
proxy_read_timeout 120s;
```

---

## 11. Security Checklist

- [ ] Set DEBUG=False
- [ ] Configure CORS origins
- [ ] Enable HTTPS/SSL
- [ ] Restrict API access (API keys, authentication)
- [ ] Validate file uploads
- [ ] Implement rate limiting
- [ ] Monitor access logs
- [ ] Regular security updates
- [ ] Backup sensitive data
- [ ] Use secrets management (environment, vaults)

---

## Support & Documentation

- **Logs**: Check `/var/log/visual-search/`
- **Health**: `curl https://example.com/health`
- **Docs**: `https://example.com/docs`
- **Metrics**: `https://example.com/api/v1/index/stats`

---

Last Updated: March 2024
