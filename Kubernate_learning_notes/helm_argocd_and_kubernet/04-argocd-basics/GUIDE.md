# Phase 4: ArgoCD & GitOps Workflow

**Estimated Time: 2 hours**

## 🎯 What You'll Learn

- What is GitOps?
- Install ArgoCD
- Deploy apps using ArgoCD
- Git as single source of truth

---

## 📖 1. GitOps Concept

**GitOps** = Git as source of truth

Traditional workflow:
```
Developer → kubectl apply → Kubernetes
(Manual, error-prone)
```

GitOps workflow:
```
Developer → Push to Git → ArgoCD → Kubernetes
(Automated, auditable, declarative)
```

### Benefits:
✅ **Audit trail** - all changes in Git  
✅ **Rollback** - revert Git commit  
✅ **RBAC** - Git access control  
✅ **Automation** - auto-sync  
✅ **Disaster recovery** - Git is backup  

---

## 📖 2. What is ArgoCD?

**ArgoCD** is a Kubernetes-native GitOps tool:
- Watches Git repository
- Automatically syncs to cluster
- Provides UI dashboard
- Manages multiple environments

```
┌─────────────┐
│ Git Repo    │ (source of truth)
│ (YAML)      │
└──────┬──────┘
       │ (watches)
    ┌──▼──────────┐
    │   ArgoCD    │
    │  (in k8s)   │
    └──┬──────────┘
       │ (deploys)
       ▼
┌──────────────┐
│ Kubernetes   │ (target state)
│  Cluster     │
└──────────────┘
```

---

## 🚀 3. Install ArgoCD

### Step 1: Create Namespace

```bash
# Create argocd namespace
kubectl create namespace argocd
kubectl get namespaces
```

### Step 2: Install ArgoCD

```bash
# Download and apply ArgoCD manifests
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Wait for all pods to start
kubectl get pods -n argocd -w

# Verify all pods are running
kubectl get all -n argocd
```

### Step 3: Access ArgoCD UI

```bash
# Get the service
kubectl get svc -n argocd

# Port-forward to access UI
kubectl port-forward svc/argocd-server -n argocd 8080:443 &

# Open in browser (ignore SSL warning)
# https://localhost:8080
```

### Step 4: Get Initial Password

```bash
# Retrieve admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# Use this to login:
# Username: admin
# Password: (from above)
```

### Step 5: Change Password (Optional)

```bash
# Use argocd CLI to change password
argocd account update-password \
  --account admin \
  --new-password <new-password> \
  --current-password <current-password> \
  --server localhost:8080 \
  --insecure
```

---

## 📁 4. Prepare Git Repository

### Step 1: Create Git Repository

```bash
# Create a new directory for GitOps configs
mkdir my-gitops-repo
cd my-gitops-repo
git init

# Or clone existing
git clone https://github.com/YOUR_USERNAME/my-gitops-repo.git
cd my-gitops-repo
```

### Step 2: Create Directory Structure

```bash
mkdir -p manifests/apps/fastapi
mkdir -p manifests/apps/nginx
mkdir -p manifests/infra
```

### Step 3: Create Helm Chart Config

Create: `manifests/apps/fastapi/Chart.yaml`

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: fastapi-app
  namespace: argocd
spec:
  project: default
  
  # Source: where ArgoCD gets the config
  source:
    repoURL: https://github.com/YOUR_USERNAME/my-gitops-repo.git
    targetRevision: main
    path: charts/my-fastapi-chart
  
  # Destination: where it deploys
  destination:
    server: https://kubernetes.default.svc
    namespace: default
  
  # Sync policy
  syncPolicy:
    automated:
      prune: true      # Delete resources not in Git
      selfHeal: true   # Resync if cluster changes
    syncOptions:
    - CreateNamespace=true
```

### Step 4: Create Service Configuration

Create: `manifests/apps/nginx/app.yaml`

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-app
  labels:
    app: nginx
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.21
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  type: NodePort
  ports:
  - port: 80
    targetPort: 80
    nodePort: 30003
```

### Step 5: Commit and Push

```bash
git add .
git commit -m "Initial GitOps setup"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/my-gitops-repo.git
git push -u origin main
```

---

## 🔗 5. Connect Git Repository to ArgoCD

### Option 1: Using UI

1. Open ArgoCD UI: `https://localhost:8080`
2. Click **Repositories** (left menu)
3. Click **Connect Repo**
4. Choose **HTTPS**
5. Fill in:
   - Repository URL: `https://github.com/YOUR_USERNAME/my-gitops-repo.git`
   - Username: your GitHub username (if private)
   - Password: your GitHub token
6. Click **Connect**

### Option 2: Using CLI

```bash
# Add repository
argocd repo add https://github.com/YOUR_USERNAME/my-gitops-repo.git \
  --username YOUR_USERNAME \
  --password YOUR_GITHUB_TOKEN \
  --insecure-skip-server-verification

# List repos
argocd repo list
```

---

## 🚀 6. Create ArgoCD Application

### Step 1: Create Application via UI

1. Click **Applications** (left menu)
2. Click **New App**
3. Fill in:

```
Application Name: fastapi-app
Project Name: default
Sync Policy: Automatic
Prune Propagation: background
Self Heal: checked

Repository URL: https://github.com/YOUR_USERNAME/my-gitops-repo.git
Revision: main
Path: charts/my-fastapi-chart

Cluster URL: https://kubernetes.default.svc
Namespace: default
```

4. Click **Create**

### Step 2: Or Use CLI

Create file: `application.yaml`

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: fastapi-app
  namespace: argocd
spec:
  project: default
  
  source:
    repoURL: https://github.com/YOUR_USERNAME/my-gitops-repo.git
    targetRevision: main
    path: charts/my-fastapi-chart
    helm:
      releaseName: fastapi
      values: |
        replicaCount: 3
        image:
          tag: v1
  
  destination:
    server: https://kubernetes.default.svc
    namespace: default
  
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
    - CreateNamespace=true
```

Deploy it:

```bash
kubectl apply -f application.yaml
```

### Step 3: Verify Sync

```bash
# Check application status
argocd app list
argocd app get fastapi-app

# Check Kubernetes resources
kubectl get all
kubectl get applications -n argocd
```

---

## 📝 7. GitOps Workflow

### Make a Change in Git

```bash
# Edit your helm values
# e.g., change replicas from 3 to 5
# in charts/my-fastapi-chart/values.yaml

replicaCount: 5  # Changed from 3

# Commit and push
git add .
git commit -m "Scale up to 5 replicas"
git push
```

### ArgoCD Automatically Syncs

```bash
# ArgoCD detects the change (within 3 minutes)
# and updates the cluster

# Check status in UI or CLI
argocd app get fastapi-app
argocd app wait fastapi-app

# Verify pods scaled
kubectl get pods -l app=fastapi-app
```

---

## 🔄 8. Multi-Environment Setup

### Structure:

```
my-gitops-repo/
├── charts/
│   └── my-fastapi-chart/
├── environments/
│   ├── dev/
│   │   └── values.yaml
│   ├── staging/
│   │   └── values.yaml
│   └── prod/
│       └── values.yaml
└── applications/
    ├── dev-app.yaml
    ├── staging-app.yaml
    └── prod-app.yaml
```

### Deploy to Dev

Create: `applications/dev-app.yaml`

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: fastapi-dev
  namespace: argocd
spec:
  source:
    repoURL: https://github.com/YOUR_USERNAME/my-gitops-repo.git
    targetRevision: main
    path: charts/my-fastapi-chart
    helm:
      valuesObject:
        replicaCount: 1
        env:
          ENVIRONMENT: dev
  destination:
    namespace: dev
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

---

## 🧹 9. Cleanup

```bash
# Delete ArgoCD application
kubectl delete application fastapi-app -n argocd
# or
argocd app delete fastapi-app

# Uninstall ArgoCD
kubectl delete namespace argocd

# Stop port-forward
killall kubectl
```

---

## ✅ Checkpoint

After this phase, you should:

- [ ] Understand GitOps principles
- [ ] Install and access ArgoCD
- [ ] Create Git repository structure
- [ ] Connect repository to ArgoCD
- [ ] Deploy apps using ArgoCD
- [ ] Understand automatic sync

---

## 📊 Useful ArgoCD Commands

| Command | Purpose |
|---------|---------|
| `argocd app list` | List all applications |
| `argocd app get APP_NAME` | Get app status |
| `argocd app sync APP_NAME` | Manual sync |
| `argocd app delete APP_NAME` | Delete app |
| `argocd repo list` | List repositories |
| `argocd account list` | List users |
| `argocd app wait APP_NAME` | Wait for sync |

---

## 🏆 Complete Learning Path

✅ Phase 1: Kubernetes Basics  
✅ Phase 2: FastAPI + Docker  
✅ Phase 3: Helm Charts  
✅ Phase 4: ArgoCD & GitOps  

You've completed the full journey! 🎓

---

## 🚀 Next Steps

- **Production Setup**: SSL/TLS, authentication, RBAC
- **CI/CD Integration**: GitHub Actions → ArgoCD
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack
- **Advanced Helm**: Kustomize, Kpt

---

**Congratulations! You're now ready for production deployments!** 🎉
