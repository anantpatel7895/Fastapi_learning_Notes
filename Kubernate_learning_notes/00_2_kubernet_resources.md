# Kubernetes Labels and Selectors

## What Are Resources in Kubernetes?

In Kubernetes, a **resource** is any object that is managed by the Kubernetes API.

### Examples of Kubernetes Resources

* Pod
* Deployment
* ReplicaSet
* Service
* ConfigMap
* Secret
* Namespace
* PersistentVolumeClaim (PVC)
* StatefulSet
* Job
* CronJob

You can view these resources using commands such as:

```bash
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get configmaps
```

---

# Labels and Selectors

**Labels** and **Selectors** are fundamental concepts in Kubernetes that enable:

* Resource Organization
* Resource Selection
* Resource Grouping

Labels are key-value pairs attached to Kubernetes resources.

Example:

```yaml
labels:
  app: fastapi
  env: dev
```

Selectors are used to find resources that match specific labels.

Example:

```yaml
selector:
  app: fastapi
```

---

# Resource Organization

Resource organization means categorizing Kubernetes resources into logical groups.

## Without Labels

Imagine a cluster containing multiple applications:

```text
FastAPI
Redis
PostgreSQL
Frontend
```

Pods might look like:

```text
pod-1
pod-2
pod-3
pod-4
pod-5
```

It is difficult to identify which pod belongs to which application.

---

## With Labels

FastAPI Pod:

```yaml
labels:
  app: fastapi
  env: dev
```

Redis Pod:

```yaml
labels:
  app: redis
  env: dev
```

Now resources are logically organized and easier to manage.

---

# Resource Selection

Resource selection means finding resources based on their labels.

For example, a Service needs to know:

> Which Pods should receive traffic?

Pods:

```yaml
labels:
  app: fastapi
```

Service:

```yaml
selector:
  app: fastapi
```

Kubernetes selects all Pods matching:

```text
app=fastapi
```

This process is called **resource selection**.

---

# Resource Grouping

Resource grouping means treating multiple resources as a single logical group.

Suppose you have:

```text
fastapi-pod-1
fastapi-pod-2
fastapi-pod-3
fastapi-pod-4
fastapi-pod-5
```

All Pods contain:

```yaml
labels:
  app: fastapi
```

Kubernetes can now group them as:

```text
Group: app=fastapi
```

You can operate on the entire group:

```bash
kubectl get pods -l app=fastapi
```

Output:

```text
fastapi-pod-1
fastapi-pod-2
fastapi-pod-3
fastapi-pod-4
fastapi-pod-5
```

This is called **resource grouping**.

---

# Real-World Analogy

Think of labels as tags attached to files.

Files:

```text
resume.docx
invoice.pdf
photo.jpg
notes.txt
```

Tags:

```text
type=document
type=image
project=k8s-learning
```

Using tags, you can:

* Organize files
* Search for files
* Group related files

Kubernetes Labels work exactly the same way, except the files are Kubernetes resources such as Pods, Deployments, and Services.

---

# Most Common Real-World Example

A Deployment creates Pods with labels.

## Deployment

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: fastapi

spec:
  replicas: 3

  selector:
    matchLabels:
      app: fastapi

  template:
    metadata:
      labels:
        app: fastapi

    spec:
      containers:
      - name: fastapi
        image: fastapi:latest
```

---

## Service

```yaml
apiVersion: v1
kind: Service

metadata:
  name: fastapi-service

spec:
  selector:
    app: fastapi

  ports:
  - port: 80
    targetPort: 8000
```

---

## Relationship

```text
Deployment
    │
    └── Creates Pods
            │
            └── label: app=fastapi
                     │
                     └── Selected By
                             │
                             └── Service
                                    selector: app=fastapi
```

The Service automatically discovers all Pods that match its selector and distributes traffic among them.

---

# Key Takeaway

Labels and Selectors form the foundation of Kubernetes orchestration.

* **Labels** identify and categorize resources.
* **Selectors** find resources based on labels.
* They enable:

  * Organization
  * Selection
  * Grouping
  * Service Discovery
  * Load Balancing
  * Scaling
  * Application Management

Without Labels and Selectors, Kubernetes components such as Deployments, Services, and ReplicaSets would not know which resources they should manage.
