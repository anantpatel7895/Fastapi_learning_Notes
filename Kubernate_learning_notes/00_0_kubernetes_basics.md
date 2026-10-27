# What is Kubernetes?

A **Kubernetes cluster** is one or more machines with Kubernetes installed. The machines can be **physical servers**, **virtual machines (VM)**, **cloud instances**, your laptop, Raspberry Pis, and more. Installing Kubernetes on these machines and connecting them together creates a Kubernetes cluster. You can then deploy applications to the cluster.


**Kubernetes (K8s)** is a **container orchestration** platform that:
- Runs Docker containers **across multiple machines**
- Auto-scales apps based on demand
- Handles updates and rollbacks
- Manages networking and storage
- Keeps apps running (self-healing)

Think of it as an **orchestra conductor** managing many musicians (containers).

---

## 🏗️ 2. Core Concepts (Must Know!)

### **Pod** 🎁 -> Container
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

### **Deployment** 📋 Kubernetes Resource or Object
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

# Responsibilities:

| Component | Main Job               |
| --------- | ---------------------- |
| Ingress   | HTTP/HTTPS routing     |
| Service   | Load balancing to Pods |
| Pod       | Runs application       |
