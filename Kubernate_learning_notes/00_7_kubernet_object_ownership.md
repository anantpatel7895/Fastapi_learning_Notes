# Kubernetes Ownership Model

## Overview

Kubernetes uses an ownership hierarchy to manage resources automatically.

Resources can own other resources through:

* Owner References
* Labels & Selectors
* Controllers

This ownership model allows Kubernetes to:

* Automatically create resources
* Automatically delete resources
* Perform self-healing
* Maintain desired state

---

# Core Concept

Kubernetes is a Desired State System.

Example:

```yaml
replicas: 2
```

You are telling Kubernetes:

> Always keep 2 pods running.

Kubernetes continuously reconciles the actual state with the desired state.

---

# Ownership Hierarchy

## Deployment Ownership

```text
Deployment
    │
    ▼
ReplicaSet
    │
    ▼
Pods
```

Example:

```text
Deployment
└── ai-case-summarization

ReplicaSet
└── ai-case-summarization-dcfbbc7d5

Pods
├── ai-case-summarization-dcfbbc7d5-5p2wf
└── ai-case-summarization-dcfbbc7d5-nrv9m
```

---

# Deployment

A Deployment is a higher-level controller.

Responsibilities:

* Manage ReplicaSets
* Rolling Updates
* Rollbacks
* Scaling
* Self-healing

Example:

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: ai-case-summarization

spec:
  replicas: 2

  selector:
    matchLabels:
      app: ai-case-summarization

  template:
    metadata:
      labels:
        app: ai-case-summarization
```

---

# ReplicaSet

ReplicaSet ensures a fixed number of Pods exist.

Example:

```yaml
replicas: 2
```

If:

```text
Running Pods = 1
```

ReplicaSet creates:

```text
New Pod = 1
```

to restore:

```text
Running Pods = 2
```

---

# Pod

Pod is the smallest deployable unit.

Contains:

* One or more containers
* Network namespace
* Storage mounts

Example:

```text
Pod

├── fastapi-container
├── sidecar-container
└── volumes
```

---

# Ownership Example

## Current State

```text
Deployment
└── ai-case-summarization

ReplicaSet
└── ai-case-summarization-dcfbbc7d5

Pods
├── pod-1
└── pod-2
```

---

# Scenario 1: Delete Pod

Command:

```bash
kubectl delete pod pod-1 -n aml
```

Result:

```text
Deployment
    │
ReplicaSet detects:
    Missing Pod

ReplicaSet creates:
    New Pod
```

Final State:

```text
Pods
├── pod-2
└── pod-3
```

Application remains available.

---

# Scenario 2: Delete ReplicaSet

Command:

```bash
kubectl delete rs ai-case-summarization-dcfbbc7d5 -n aml
```

Result:

```text
ReplicaSet deleted
Pods deleted
```

However:

```text
Deployment notices ReplicaSet missing
```

Deployment creates:

```text
New ReplicaSet
New Pods
```

Application recovers automatically.

---

# Scenario 3: Delete Deployment

Command:

```bash
kubectl delete deployment ai-case-summarization -n aml
```

Result:

```text
Deployment deleted

↓

ReplicaSet deleted

↓

Pods deleted
```

Final State:

```text
No Deployment
No ReplicaSet
No Pods
```

Application stops.

---

# Ownership Chain

```text
Delete Deployment

↓

ReplicaSet deleted

↓

Pods deleted
```

This behavior is called:

```text
Cascading Deletion
```

---

# Service Ownership

Service is NOT owned by Deployment.

Example:

```text
Deployment
    │
    ▼
Pods

Service
    │
    ▼
Routes Traffic
```

Service only selects Pods using labels.

Example:

```yaml
selector:
  app: ai-case-summarization
```

---

# Delete Deployment Example

Before:

```text
Deployment
ReplicaSet
Pods
Service
```

Delete:

```bash
kubectl delete deployment ai-case-summarization
```

After:

```text
Deployment ❌

ReplicaSet ❌

Pods ❌

Service ✅
```

Service remains.

---

# Verify Service

```bash
kubectl get svc -n aml
```

Output:

```text
NAME                    TYPE
ai-case-summarization   ClusterIP
```

Service exists.

However:

```text
Endpoints = 0
```

because no Pods exist.

---

# Persistent Volume Ownership

Storage is generally NOT deleted automatically.

Example:

```text
Deployment

↓

Pod

↓

PVC

↓

PV
```

Deleting Deployment:

```text
Deployment ❌
Pod ❌

PVC ✅
PV ✅
```

Data remains.

---

# ConfigMap Ownership

ConfigMaps are separate resources.

Deleting Deployment:

```text
Deployment ❌

ConfigMap ✅
```

unless explicitly managed by Helm.

---

# Secret Ownership

Deleting Deployment:

```text
Deployment ❌

Secret ✅
```

Secret remains.

---

# Ingress Ownership

Deleting Deployment:

```text
Deployment ❌

Ingress ✅
```

Ingress remains.

---

# Helm Ownership Model

Helm manages resources as a release.

Example:

```text
Release

├── Deployment
├── Service
├── ConfigMap
├── Secret
├── HPA
└── Ingress
```

Install:

```bash
helm install ai-case-summarization .
```

---

# Helm Uninstall

Command:

```bash
helm uninstall ai-case-summarization
```

Result:

```text
Deployment ❌
ReplicaSet ❌
Pods ❌
Service ❌
ConfigMap ❌
Secret ❌
Ingress ❌
HPA ❌
```

Entire release removed.

---

# Kubernetes Garbage Collection

Kubernetes automatically removes child resources.

Example:

```text
Deployment
 └── ReplicaSet
      └── Pod
```

Delete Deployment:

```text
Deployment removed

↓

OwnerReference removed

↓

Garbage Collector runs

↓

ReplicaSet removed

↓

Pods removed
```

---

# Useful Commands

## View Deployments

```bash
kubectl get deploy -n aml
```

---

## View ReplicaSets

```bash
kubectl get rs -n aml
```

---

## View Pods

```bash
kubectl get pods -n aml
```

---

## Describe Deployment

```bash
kubectl describe deployment ai-case-summarization -n aml
```

---

## Describe ReplicaSet

```bash
kubectl describe rs ai-case-summarization-dcfbbc7d5 -n aml
```

---

## View Owner References

```bash
kubectl get pod POD_NAME -o yaml
```

Example:

```yaml
ownerReferences:
- apiVersion: apps/v1
  kind: ReplicaSet
  name: ai-case-summarization-dcfbbc7d5
```

---

# Production Best Practices

## Restart Deployment

Avoid deleting Pods manually.

Use:

```bash
kubectl rollout restart deployment ai-case-summarization -n aml
```

Benefits:

* Zero downtime
* Controlled rollout
* Safe replacement

---

## Scale Deployment

```bash
kubectl scale deployment ai-case-summarization \
  --replicas=5 \
  -n aml
```

---

## Rollback Deployment

```bash
kubectl rollout undo deployment ai-case-summarization -n aml
```

---

# Summary

```text
Deployment
    │
    ▼
ReplicaSet
    │
    ▼
Pods
```

Delete Pod:
✔ New Pod created

Delete ReplicaSet:
✔ New ReplicaSet created by Deployment

Delete Deployment:
✔ ReplicaSet deleted
✔ Pods deleted
✘ Application stops

Service:
✔ Remains

PVC/PV:
✔ Usually remain

ConfigMap:
✔ Remains

Secret:
✔ Remains

Helm Uninstall:
✔ Everything in release removed

```

