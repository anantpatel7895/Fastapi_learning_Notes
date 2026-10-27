# Kubernetes Namespace - Complete Guide

## What is a Namespace?

A **Namespace** is a logical partition inside a Kubernetes cluster used to organize, isolate, and manage resources.

Think of a namespace as a folder inside a filesystem.

```text
Kubernetes Cluster
│
├── Namespace: team-a
├── Namespace: team-b
├── Namespace: production
└── Namespace: development
```

Resources inside one namespace are logically separated from resources in another namespace.

---

# Why Do We Need Namespaces?

Imagine a cluster shared by multiple teams.

Without namespaces:

```text
Cluster
│
├── Deployment: app
├── Deployment: app
├── Service: api
├── Service: api
└── ConfigMap: config
```

Problems:

* Name conflicts
* Difficult management
* No isolation
* Hard to apply permissions
* Hard to manage resources

---

With namespaces:

```text
Cluster
│
├── team-a
│   ├── Deployment: app
│   └── Service: api
│
├── team-b
│   ├── Deployment: app
│   └── Service: api
│
└── team-c
    ├── Deployment: app
    └── Service: api
```

No conflicts occur because names are unique only within a namespace.

---

# Namespace Scope

Resource identity is:

```text
<namespace>/<resource-name>
```

Example:

```text
team-a/app
team-b/app
```

Both can exist simultaneously.

---

# Creating a Namespace

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-a
```

Apply:

```bash
kubectl apply -f namespace.yaml
```

Verify:

```bash
kubectl get namespaces
```

Output:

```text
NAME              STATUS
default           Active
kube-system       Active
tenant-a          Active
```

---

# Creating Resources Inside a Namespace

## Deployment

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: my-app
  namespace: tenant-a

spec:
  replicas: 2
  ...
```

Create:

```bash
kubectl apply -f deployment.yaml
```

View:

```bash
kubectl get deployments -n tenant-a
```

---

# Default Namespace

If no namespace is specified:

```yaml
metadata:
  name: my-app
```

Kubernetes places the resource into:

```text
default
```

namespace.

Equivalent to:

```yaml
metadata:
  name: my-app
  namespace: default
```

---

# Built-in Namespaces

## default

Used for user workloads when no namespace is specified.

```text
default
```

---

## kube-system

Contains Kubernetes control plane components.

Examples:

```text
CoreDNS
kube-proxy
etcd
scheduler
controller-manager
```

View:

```bash
kubectl get pods -n kube-system
```

---

## kube-public

Contains publicly readable cluster information.

```text
kube-public
```

---

## kube-node-lease

Stores node heartbeat information.

```text
kube-node-lease
```

---

# Namespace Isolation

Namespaces provide logical isolation.

Example:

```text
Namespace A
│
├── Pod A
└── Service A

Namespace B
│
├── Pod B
└── Service B
```

Resources are separated logically.

---

# Can Resources Have Same Names?

Yes.

Namespace A:

```yaml
metadata:
  name: app
```

Namespace B:

```yaml
metadata:
  name: app
```

Valid:

```text
tenant-a/app
tenant-b/app
```

---

# Namespace vs Labels

Many beginners confuse these.

## Namespace

Used for:

* Isolation
* Security
* Multi-tenancy
* Resource organization

Example:

```yaml
metadata:
  namespace: tenant-a
```

---

## Labels

Used for:

* Grouping
* Selection
* Filtering
* Service routing

Example:

```yaml
labels:
  app: myapp
  version: v1
```

---

Comparison:

| Feature           | Namespace | Label |
| ----------------- | --------- | ----- |
| Isolation         | ✅         | ❌     |
| Service Selection | ❌         | ✅     |
| Resource Grouping | ✅         | ✅     |
| Multi-Tenancy     | ✅         | ❌     |
| Filtering         | Limited   | ✅     |

---

# Namespace and Services

## Service Can Discover Pods Only in Same Namespace

Example:

Namespace A:

```yaml
kind: Service
metadata:
  namespace: team-a
```

Selector:

```yaml
selector:
  app: myapp
```

Kubernetes searches only:

```text
team-a
```

Pods.

It does not search:

```text
team-b
team-c
default
```

---

# Cross Namespace Communication

Allowed.

Example:

```text
team-a
└── user-service

team-b
└── frontend-pod
```

Frontend can call:

```text
http://user-service.team-a
```

or

```text
http://user-service.team-a.svc.cluster.local
```

Flow:

```text
Frontend Pod
      │
      ▼
user-service.team-a
      │
      ▼
Service
      │
      ▼
Pods
```

---

# DNS in Namespaces

## Same Namespace

```text
http://user-service
```

Works.

---

## Different Namespace

```text
http://user-service.team-a
```

Works.

---

## Fully Qualified Name

```text
http://user-service.team-a.svc.cluster.local
```

Always works.

---

# Resource Quotas

Namespaces can enforce resource limits.

Example:

```yaml
apiVersion: v1
kind: ResourceQuota

metadata:
  name: team-a-quota
  namespace: team-a

spec:
  hard:
    pods: "10"
    requests.cpu: "4"
    requests.memory: "8Gi"
```

Result:

```text
team-a cannot exceed:
- 10 Pods
- 4 CPUs
- 8Gi Memory
```

---

# RBAC and Namespaces

Permissions can be restricted per namespace.

Example:

```text
Developer A
   ↓
Only team-a namespace

Developer B
   ↓
Only team-b namespace
```

This is one of the most common production use cases.

---

# Multi-Tenant Architecture

```text
Cluster
│
├── tenant-a
│   ├── Deployment
│   ├── Service
│   └── ConfigMap
│
├── tenant-b
│   ├── Deployment
│   ├── Service
│   └── ConfigMap
│
└── tenant-c
    ├── Deployment
    ├── Service
    └── ConfigMap
```

All tenants share the same cluster while remaining logically isolated.

---

# Useful Commands

## List Namespaces

```bash
kubectl get namespaces
```

---

## Create Namespace

```bash
kubectl create namespace dev
```

---

## Get Pods in Namespace

```bash
kubectl get pods -n dev
```

---

## Get All Pods

```bash
kubectl get pods -A
```

---

## Set Default Namespace

```bash
kubectl config set-context --current --namespace=dev
```

---

## Delete Namespace

```bash
kubectl delete namespace dev
```

Deletes all namespaced resources inside it.

---

# Interview Summary

```text
Namespace = Logical partition inside a Kubernetes cluster.

Purpose:
- Resource isolation
- Multi-tenancy
- RBAC separation
- Resource quota management
- Organizational grouping

Key Rules:
- Resources with the same name can exist in different namespaces.
- Service selectors only work within the same namespace.
- Pods can communicate across namespaces using Service DNS names.
- Namespaces provide logical isolation, not complete network isolation.
```

## One-Line Definition

```text
A Namespace is a virtual cluster inside a Kubernetes cluster that provides logical isolation and organization of resources.
```

