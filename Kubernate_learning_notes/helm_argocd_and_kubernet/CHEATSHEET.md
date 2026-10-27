# ⚡ Quick Reference Cheat Sheet

## 🐳 Docker Commands

```bash
# Build image
docker build -t my-app:v1 .

# Run container
docker run -p 8000:8000 my-app:v1

# List images
docker images

# Login and push
docker login
docker tag my-app:v1 USERNAME/my-app:v1
docker push USERNAME/my-app:v1

# Remove image
docker rmi my-app:v1
```

---

## ☸️ Kubernetes Commands

### Cluster Management
```bash
# Start minikube
minikube start --cpus=2 --memory=2048

# Stop minikube
minikube stop

# Check cluster status
kubectl cluster-info

# Get nodes
kubectl get nodes
```

### Deployment
```bash
# Apply manifest
kubectl apply -f deployment.yaml

# Get deployments
kubectl get deployments

# Get pods
kubectl get pods
kubectl get pods -w  # Watch

# Describe pod
kubectl describe pod POD_NAME

# Get logs
kubectl logs POD_NAME
kubectl logs -l app=myapp  # By label
kubectl logs -f POD_NAME   # Follow

# Port forward
kubectl port-forward pod/POD_NAME 8080:8000
kubectl port-forward svc/SERVICE_NAME 8080:80
```

### Delete
```bash
# Delete pod
kubectl delete pod POD_NAME

# Delete deployment
kubectl delete deployment DEPLOYMENT_NAME

# Delete by file
kubectl delete -f deployment.yaml
```

### Troubleshooting
```bash
# Get pod details
kubectl describe pod POD_NAME

# Execute command in pod
kubectl exec -it POD_NAME -- bash

# Check resource usage
kubectl top pods
kubectl top nodes
```

---

## 📦 Helm Commands

### Chart Management
```bash
# Create chart
helm create my-chart

# Lint chart
helm lint my-chart

# Template (see generated YAML)
helm template my-chart

# Validate
helm template my-chart | kubectl apply -f - --dry-run=client
```

### Installation
```bash
# Install release
helm install my-release ./my-chart

# Install with custom values
helm install my-release ./my-chart -f values.yaml
helm install my-release ./my-chart --set key=value

# List releases
helm list
```

### Updates
```bash
# Upgrade release
helm upgrade my-release ./my-chart

# Upgrade with values
helm upgrade my-release ./my-chart -f new-values.yaml

# Check history
helm history my-release

# Rollback
helm rollback my-release 1  # To version 1
```

### Uninstall
```bash
# Uninstall release
helm uninstall my-release

# Verify removal
helm list
kubectl get all
```

---

## 🤖 ArgoCD Commands

### Repository
```bash
# Add repository
argocd repo add https://github.com/username/repo.git

# List repositories
argocd repo list
```

### Application
```bash
# List applications
argocd app list

# Get app status
argocd app get app-name

# Sync manually
argocd app sync app-name

# Wait for sync
argocd app wait app-name

# Delete app
argocd app delete app-name
```

### UI
```bash
# Port-forward to UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# Get initial password
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath="{.data.password}" | base64 -d
```

---

## 📝 YAML Snippets

### Pod
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
  - name: my-container
    image: my-image:v1
    ports:
    - containerPort: 8000
```

### Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: my-app
  template:
    metadata:
      labels:
        app: my-app
    spec:
      containers:
      - name: my-app
        image: my-image:v1
        ports:
        - containerPort: 8000
```

### Service
```yaml
apiVersion: v1
kind: Service
metadata:
  name: my-service
spec:
  selector:
    app: my-app
  type: NodePort
  ports:
  - port: 80
    targetPort: 8000
    nodePort: 30000
```

### ConfigMap
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  DEBUG: "false"
  LOG_LEVEL: "info"
```

### Secret
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secret
type: Opaque
data:
  password: bXlwYXNzd29yZA==  # base64 encoded
```

---

## 🔄 Complete Workflow Example

```bash
# 1. Create and test FastAPI app
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn
uvicorn main:app --reload

# 2. Build Docker image
docker build -t my-app:v1 .
docker run -p 8000:8000 my-app:v1

# 3. Start Kubernetes
minikube start
minikube image load my-app:v1

# 4. Deploy with Helm
helm create my-chart
# ... edit values.yaml, templates ...
helm install my-app ./my-chart

# 5. Setup ArgoCD
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl port-forward svc/argocd-server -n argocd 8080:443

# 6. Create Git repo and ArgoCD app
# ... push to GitHub ...
argocd repo add https://github.com/user/repo.git
argocd app create my-app --repo ... --path ... --dest-server ...

# 7. Verify and monitor
kubectl get all
argocd app get my-app
kubectl logs -l app=my-app -f
```

---

## 🐛 Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| Pod stuck in Pending | `kubectl describe pod` - check resources |
| Image not found | `minikube image load my-app:v1` |
| Port already in use | Change port or kill process: `lsof -i :8000` |
| Service not accessible | Check selectors match labels |
| ArgoCD sync failing | Check Git credentials, branch name |
| Deployment rollback | `kubectl rollout undo deployment/name` |

---

## 📚 Resources

- **Kubernetes**: https://kubernetes.io/docs/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Helm**: https://helm.sh/docs/
- **ArgoCD**: https://argoproj.github.io/argo-cd/

---

**Save this file for quick reference!** 📌
