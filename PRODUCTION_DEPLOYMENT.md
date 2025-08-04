# Production Deployment Guide

## 🚀 Moving from Demo to Production

This guide will help you deploy the dual RAG system in a production environment with full Ollama integration and ChromaDB persistence.

## 📋 Prerequisites

### 1. Install Ollama
```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

### 2. Pull Required Models
```bash
# Start Ollama service
ollama serve

# In another terminal, pull the models
ollama pull nomic-embed-text    # For embeddings
ollama pull llama3.1           # For chat/generation
```

### 3. Verify Ollama Installation
```bash
curl http://localhost:11434
# Should return: "Ollama is running"
```

## 🔧 Production Configuration

### 1. Update Configuration
Edit `config.py` for production settings:

```python
# Production Configuration
OLLAMA_BASE_URL = "http://localhost:11434"  # Or your Ollama server
EMBEDDING_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.1"

# ChromaDB Configuration
CHROMA_PERSIST_DIRECTORY = "/var/lib/chromadb"  # Persistent storage
USER_TRAINING_COLLECTION = "user_training_docs"
INCIDENT_COLLECTION = "incident_reports"

# Performance Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
MAX_CONCURRENT_REQUESTS = 10

# Security Settings
API_HOST = "0.0.0.0"  # Or specific IP
API_PORT = 8000
ENABLE_CORS = False  # Disable in production
ALLOWED_ORIGINS = ["https://your-chatbot-domain.com"]
```

### 2. Environment Variables
Create `.env` file:

```bash
# .env
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=nomic-embed-text
CHAT_MODEL=llama3.1
CHROMA_PERSIST_DIRECTORY=/var/lib/chromadb
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

### 3. Production Dependencies
Update `requirements.txt`:

```txt
fastapi>=0.100.0
uvicorn[standard]>=0.20.0
langchain>=0.1.0
langchain-community>=0.0.10
chromadb>=0.4.0
ollama>=0.1.0
pandas>=2.0.0
openpyxl>=3.0.0
python-multipart>=0.0.5
pydantic>=2.0.0
sentence-transformers>=2.2.0
python-dotenv>=0.19.0
gunicorn>=20.1.0
prometheus-client>=0.16.0
structlog>=22.0.0
```

## 🐳 Docker Deployment

### 1. Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directory for ChromaDB persistence
RUN mkdir -p /var/lib/chromadb

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run the application
CMD ["python", "main.py"]
```

### 2. Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0
    restart: unless-stopped

  rag-system:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - chromadb_data:/var/lib/chromadb
      - ./logs:/app/logs
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - CHROMA_PERSIST_DIRECTORY=/var/lib/chromadb
    depends_on:
      - ollama
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  ollama_data:
  chromadb_data:
```

## 🔒 Security Enhancements

### 1. Add Authentication
Create `auth.py`:

```python
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, os.getenv("JWT_SECRET"), algorithms=["HS256"])
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )
```

### 2. Rate Limiting
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/v1/query")
@limiter.limit("10/minute")
async def process_query(request: Request, query_request: QueryRequest):
    # Your existing code
```

## 📊 Monitoring and Logging

### 1. Structured Logging
```python
import structlog
import logging

# Configure structured logging
logging.basicConfig(
    format="%(message)s",
    stream=sys.stdout,
    level=logging.INFO,
)

logger = structlog.get_logger()

# Usage in your code
logger.info("Query processed", 
           query_type=query_type, 
           response_time=response_time,
           user_id=user_id)
```

### 2. Metrics Collection
```python
from prometheus_client import Counter, Histogram, generate_latest

# Metrics
QUERY_COUNTER = Counter('rag_queries_total', 'Total queries processed', ['query_type'])
RESPONSE_TIME = Histogram('rag_response_time_seconds', 'Response time')

# In your endpoint
@RESPONSE_TIME.time()
def process_query():
    # Your code
    QUERY_COUNTER.labels(query_type=query_type).inc()
```

## 🚀 Deployment Steps

### 1. Server Setup
```bash
# Create application user
sudo useradd -m -s /bin/bash ragapp

# Create directories
sudo mkdir -p /opt/rag-system
sudo mkdir -p /var/lib/chromadb
sudo mkdir -p /var/log/rag-system

# Set permissions
sudo chown -R ragapp:ragapp /opt/rag-system
sudo chown -R ragapp:ragapp /var/lib/chromadb
sudo chown -R ragapp:ragapp /var/log/rag-system
```

### 2. Application Deployment
```bash
# Copy application files
sudo cp -r /Users/dev/Desktop/Langgraph-RAG/* /opt/rag-system/
sudo chown -R ragapp:ragapp /opt/rag-system

# Install dependencies
cd /opt/rag-system
sudo -u ragapp python -m venv venv
sudo -u ragapp ./venv/bin/pip install -r requirements.txt
```

### 3. Systemd Service
Create `/etc/systemd/system/rag-system.service`:

```ini
[Unit]
Description=Dual RAG System API
After=network.target ollama.service
Requires=ollama.service

[Service]
Type=exec
User=ragapp
Group=ragapp
WorkingDirectory=/opt/rag-system
Environment=PATH=/opt/rag-system/venv/bin
ExecStart=/opt/rag-system/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 4. Start Services
```bash
# Enable and start services
sudo systemctl daemon-reload
sudo systemctl enable rag-system
sudo systemctl start rag-system

# Check status
sudo systemctl status rag-system
```

## 🔧 Performance Optimization

### 1. Gunicorn Configuration
Create `gunicorn.conf.py`:

```python
bind = "0.0.0.0:8000"
workers = 4
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
preload_app = True
```

### 2. Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

## 📈 Scaling Considerations

### 1. Horizontal Scaling
- Use load balancer (HAProxy/Nginx)
- Multiple API instances
- Shared ChromaDB storage
- Redis for caching

### 2. Database Scaling
- Consider Pinecone or Weaviate for large scale
- Implement connection pooling
- Add read replicas

### 3. Monitoring
- Prometheus + Grafana
- ELK Stack for logs
- Health checks and alerting

## ✅ Production Checklist

- [ ] Ollama installed and models pulled
- [ ] ChromaDB persistent storage configured
- [ ] Authentication implemented
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Monitoring setup
- [ ] SSL/TLS certificates
- [ ] Backup strategy
- [ ] Load testing completed
- [ ] Security audit performed

## 🔄 Maintenance

### Regular Tasks
- Monitor disk usage (ChromaDB grows over time)
- Update Ollama models periodically
- Backup ChromaDB data
- Monitor API performance metrics
- Review and rotate logs

### Troubleshooting
- Check Ollama service status
- Verify ChromaDB permissions
- Monitor memory usage
- Check API response times
- Review error logs

The system is now ready for production deployment with full Ollama integration and enterprise-grade features!
