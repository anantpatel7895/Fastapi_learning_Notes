# Phase 2: FastAPI Application & Docker

**Estimated Time: 2 hours**

## 🎯 What You'll Learn

- Build a FastAPI application
- Containerize it with Docker
- Deploy to Kubernetes

---

## 📖 1. FastAPI Basics

**FastAPI** is a modern Python web framework:
- ⚡ Fast (high performance)
- 📖 Auto-generated API documentation
- 🔒 Built-in validation
- 🐍 Python-native (easy syntax)

---

## 🚀 2. Build Your First FastAPI App

### Step 1: Setup Project

```bash
# Create project directory
mkdir my-fastapi-app
cd my-fastapi-app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn pydantic
```

### Step 2: Create Main App

Create file: `main.py`

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from datetime import datetime

app = FastAPI(
    title="Learning API",
    description="My first FastAPI app for Kubernetes",
    version="1.0.0"
)

# Data Models
class Message(BaseModel):
    text: str
    author: Optional[str] = "Anonymous"

class MessageResponse(BaseModel):
    id: int
    text: str
    author: str
    timestamp: str

# In-memory database (just for learning)
messages_db: List[MessageResponse] = []
message_counter = 0

# Routes
@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Welcome to Learning FastAPI!",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    """Health check endpoint (for Kubernetes)"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/messages")
def get_messages(limit: Optional[int] = 10):
    """Get all messages"""
    return {
        "total": len(messages_db),
        "messages": messages_db[-limit:]
    }

@app.post("/api/messages")
def create_message(msg: Message):
    """Create a new message"""
    global message_counter
    message_counter += 1
    
    response = MessageResponse(
        id=message_counter,
        text=msg.text,
        author=msg.author,
        timestamp=datetime.now().isoformat()
    )
    messages_db.append(response)
    return response

@app.get("/api/messages/{message_id}")
def get_message(message_id: int):
    """Get a specific message"""
    for msg in messages_db:
        if msg.id == message_id:
            return msg
    raise HTTPException(status_code=404, detail="Message not found")

@app.get("/info")
def get_info():
    """Get app info"""
    return {
        "app": "Learning FastAPI",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "debug": os.getenv("DEBUG", "false")
    }
```

### Step 3: Test Locally

```bash
# Run the app
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# In another terminal, test it:
curl http://localhost:8000/
curl http://localhost:8000/docs  # Interactive API docs!
curl http://localhost:8000/health
curl -X POST http://localhost:8000/api/messages \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World", "author": "Me"}'
```

---

## 🐳 3. Containerize with Docker

### Step 1: Create Dockerfile

Create file: `Dockerfile`

```dockerfile
# Use official Python runtime
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code
COPY main.py .

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Run app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Step 2: Create Requirements File

Create file: `requirements.txt`

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
```

### Step 3: Build Docker Image

```bash
# Build image (tagged as my-fastapi:v1)
docker build -t my-fastapi:v1 .

# List images
docker images

# Test it locally
docker run -p 8000:8000 my-fastapi:v1

# In another terminal:
curl http://localhost:8000/docs
```

### Step 4: Push to Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag for your registry (replace USERNAME)
docker tag my-fastapi:v1 USERNAME/my-fastapi:v1

# Push
docker push USERNAME/my-fastapi:v1
```

---

## ☸️ 4. Deploy to Kubernetes

### Step 1: Create Kubernetes Deployment

Create file: `k8s-deployment.yaml`

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-app
  labels:
    app: fastapi-app
spec:
  replicas: 3  # 3 pods
  selector:
    matchLabels:
      app: fastapi-app
  template:
    metadata:
      labels:
        app: fastapi-app
    spec:
      containers:
      - name: fastapi
        image: my-fastapi:v1  # Change to USERNAME/my-fastapi:v1 if using Docker Hub
        imagePullPolicy: Never  # For local minikube
        ports:
        - containerPort: 8000
          name: http
        
        # Environment variables
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: DEBUG
          value: "false"
        
        # Readiness probe (is app ready?)
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
        
        # Liveness probe (is app still alive?)
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 15
          periodSeconds: 10
        
        # Resource limits
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
```

### Step 2: Create Service

Create file: `k8s-service.yaml`

```yaml
apiVersion: v1
kind: Service
metadata:
  name: fastapi-service
spec:
  selector:
    app: fastapi-app
  type: NodePort
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
    nodePort: 30001
```

### Step 3: Deploy!

```bash
# Make sure Docker image is available in minikube
# If using local image, tag it properly:
docker tag my-fastapi:v1 my-fastapi:v1
minikube image load my-fastapi:v1

# Deploy
kubectl apply -f k8s-deployment.yaml
kubectl apply -f k8s-service.yaml

# Check status
kubectl get deployments
kubectl get pods
kubectl get services

# Watch pods starting
kubectl get pods -w

# Check logs
kubectl logs -l app=fastapi-app -f

# Get service URL
minikube service fastapi-service --url

# Access the app
curl http://localhost:30001/
curl http://localhost:30001/docs
```

---

## 📊 5. Verify Everything Works

```bash
# Check pod details
kubectl describe pod -l app=fastapi-app

# Test endpoints
curl http://localhost:30001/health
curl http://localhost:30001/api/messages

# Check resource usage
kubectl top pods

# View logs
kubectl logs -l app=fastapi-app --tail=50
```

---

## 🧹 6. Cleanup

```bash
# Delete Kubernetes resources
kubectl delete deployment fastapi-app
kubectl delete service fastapi-service

# Stop minikube
minikube stop

# Clean up Docker (optional)
docker rmi my-fastapi:v1
```

---

## ✅ Checkpoint

After this phase, you should:

- [ ] Understand FastAPI basics
- [ ] Create a working FastAPI application
- [ ] Build a Docker image
- [ ] Deploy to Kubernetes
- [ ] Access your app via service

---

## 📁 Project Structure

```
my-fastapi-app/
├── main.py
├── requirements.txt
├── Dockerfile
├── k8s-deployment.yaml
├── k8s-service.yaml
└── venv/
```

---

## 💡 Troubleshooting

### Image not found error?
```bash
# Load Docker image into minikube
minikube image load my-fastapi:v1
kubectl set image deployment/fastapi-app fastapi=my-fastapi:v1
```

### Pod stuck in CrashLoopBackOff?
```bash
kubectl logs POD_NAME  # Check errors
kubectl describe pod POD_NAME
```

### Can't access service?
```bash
kubectl port-forward svc/fastapi-service 8000:80
curl http://localhost:8000
```

---

**Ready for Phase 3? Helm Charts come next!** 🎯
