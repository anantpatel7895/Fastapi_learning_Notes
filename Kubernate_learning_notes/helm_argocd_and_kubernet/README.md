# Kubernetes, Helm, and ArgoCD Learning Guide

**For Beginners** - Step by step tutorial with Python & FastAPI

## 📚 Course Structure

### **Phase 1: Kubernetes Basics** (Days 1-2)
- [01-kubernetes-basics](./01-kubernetes-basics/) - Core concepts

### **Phase 2: Docker & FastAPI** (Days 3-4)
- [02-fastapi-app](./02-fastapi-app/) - Build containerized app

### **Phase 3: Helm Charts** (Days 5-7)
- [03-helm-basics](./03-helm-basics/) - Package management

### **Phase 4: ArgoCD & GitOps** (Days 8-10)
- [04-argocd-basics](./04-argocd-basics/) - Deployment automation

---

## ⚙️ Prerequisites

### Install on macOS:

```bash
# 1. Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install Docker Desktop
brew install --cask docker

# 3. Install Kubernetes tools
brew install kubectl helm minikube

# 4. Verify installations
docker --version
kubectl version --client
helm version
minikube version
```

### Start Minikube (local Kubernetes cluster)

```bash
# Start cluster (2 CPUs, 2GB RAM)
minikube start --cpus=2 --memory=2048

# Verify it's running
kubectl cluster-info
kubectl get nodes
```

---

## 🎯 Learning Goals

By the end of this course, you'll be able to:

✅ Deploy Python apps to Kubernetes  
✅ Package apps with Helm  
✅ Use ArgoCD for GitOps deployment  
✅ Manage configs and secrets  
✅ Monitor and troubleshoot  

---

## 📖 Quick Navigation

| Phase | Topic | Time |
|-------|-------|------|
| 1️⃣ | Kubernetes Basics | 2 hours |
| 2️⃣ | FastAPI + Docker | 2 hours |
| 3️⃣ | Helm Charts | 3 hours |
| 4️⃣ | ArgoCD Setup | 2 hours |

---

## 🚀 Quick Start

```bash
# Start with Phase 1
cd 01-kubernetes-basics
cat GUIDE.md

# Then follow each phase in order
```

---

## 📝 Notes

- Each folder has a `GUIDE.md` with step-by-step instructions
- `example/` folders contain working code
- Commands are macOS zsh compatible

---

**Happy Learning! 🎓**
