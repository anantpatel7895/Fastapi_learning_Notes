# Phase 1: Kubernetes Basics for Beginners

**Estimated Time: 2 hours**

## 🎯 What You'll Learn

- What is Kubernetes?
- Core concepts: Pods, Deployments, Services
- Deploy your first app

---

## 📖 1. What is Kubernetes?

**Kubernetes (K8s)** is a container orchestration platform that:
- Runs Docker containers across multiple machines
- Auto-scales apps based on demand
- Handles updates and rollbacks
- Manages networking and storage
- Keeps apps running (self-healing)

Think of it as an **orchestra conductor** managing many musicians (containers).

---

## 🏗️ 2. Core Concepts (Must Know!)

### **Pod** 🎁
- Smallest unit in Kubernetes
- Contains one or more containers (usually 1)
- Can share storage and networking
- Ephemeral (temporary, can be deleted)

```
┌─────────────────┐
│      Pod        │
│  ┌───────────┐  │
│  │ Container │  │
│  │ (Docker)  │  │
│  └───────────┘  │
└─────────────────┘
```

### **Deployment** 📋
- Manages multiple Pod replicas
- Ensures desired number of pods are running
- Handles updates and rollbacks
- Auto-restarts failed pods

```
┌──────────────────────────────────┐
│       Deployment                 │
│  ┌────┐  ┌────┐  ┌────┐        │
│  │Pod1│  │Pod2│  │Pod3│  (3x)  │
│  └────┘  └────┘  └────┘        │
└──────────────────────────────────┘
```

### **Service** 🌐
- Exposes pods to outside world (or internal)
- Load balances traffic
- Provides stable IP address
- Types: ClusterIP, NodePort, LoadBalancer

```
┌──────────────┐
│   Service    │ ← External traffic
│  (Port 8080) │
├──────────────┤
│ ┌───┐        │
│ │Pod│  Port 5000
│ └───┘        │
└──────────────┘
```

---

## 🚀 3. Hands-On: Deploy First App

### Step 1: Check Your Cluster

```bash
# Check if minikube is running
minikube status

# If not running, start it
minikube start --cpus=2 --memory=2048

# Verify kubectl can connect
kubectl cluster-info
```

### Step 2: Deploy Using YAML

Create a file: `nginx-deployment.yaml`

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
        image: nginx:latest
        ports:
        - containerPort: 80
```

Deploy it:

```bash
# Apply the deployment
kubectl apply -f nginx-deployment.yaml

# Watch pods being created
kubectl get pods -w

# Check deployment status
kubectl get deployments
kubectl describe deployment nginx-app
```

### Step 3: Expose with Service

Create: `nginx-service.yaml`

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  selector:
    app: nginx
  type: NodePort
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
    nodePort: 30000
```

Deploy service:

```bash
kubectl apply -f nginx-service.yaml
kubectl get services
```

### Step 4: Access Your App

```bash
# Get the service URL (for minikube)
minikube service nginx-service --url

# Or access directly
curl http://localhost:30000
```

---

## 📝 4. Essential kubectl Commands

| Command | What It Does |
|---------|--------------|
| `kubectl get pods` | List all pods |
| `kubectl get deployments` | List all deployments |
| `kubectl get services` | List all services |
| `kubectl describe pod POD_NAME` | Details about a pod |
| `kubectl logs POD_NAME` | View pod logs |
| `kubectl delete pod POD_NAME` | Delete a pod |
| `kubectl delete deployment DEPLOYMENT_NAME` | Delete deployment |
| `kubectl exec -it POD_NAME -- bash` | SSH into container |
| `kubectl port-forward POD_NAME 8080:8080` | Port forwarding |

---

## 🧹 5. Cleanup

```bash
# Delete all resources
kubectl delete deployment nginx-app
kubectl delete service nginx-service

# Or delete by file
kubectl delete -f nginx-deployment.yaml
kubectl delete -f nginx-service.yaml

# Stop minikube
minikube stop
```

---

## ✅ Checkpoint

After completing this phase, you should understand:

- [ ] What Kubernetes is and why it's useful
- [ ] What Pods, Deployments, and Services do
- [ ] How to deploy an app with kubectl
- [ ] How to access your deployed app
- [ ] Basic kubectl commands

---

## 🎓 Next Steps

Once you're comfortable with these concepts:

1. Read: [Kubernetes Official Docs](https://kubernetes.io/docs/)
2. Practice: Deploy more apps
3. Learn: Move to Phase 2 (FastAPI + Docker)

---

## 💡 Troubleshooting

### Pods are stuck in Pending state?
```bash
kubectl describe pod POD_NAME
kubectl top nodes  # Check if resources available
```

### Service not accessible?
```bash
kubectl get service nginx-service
kubectl describe service nginx-service
kubectl logs -l app=nginx  # Check pod logs
```

### Minikube issues?
```bash
minikube delete  # Reset everything
minikube start --cpus=2 --memory=2048
```

---

**Ready for Phase 2? Move to `02-fastapi-app/`** 🚀
