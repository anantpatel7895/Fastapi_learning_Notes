# Kubernetes Service — Detailed Guide

# What is a Kubernetes Service?

In Kubernetes, a **Service** is an abstraction layer that exposes a set of Pods through a stable network endpoint.

A Service provides:

* Stable IP address
* Stable DNS name
* Load balancing
* Service discovery
* Communication between applications

---

# Why Kubernetes Services Are Needed

## The Core Problem

Pods in Kubernetes are **ephemeral**.

This means:

* Pods can die
* Pods can restart
* Pod IPs change frequently

Example:

```text id="k7m3q"
Pod A IP = 10.1.0.5
```

After restart:

```text id="m2v8p"
Pod A IP = 10.1.0.9
```

If applications directly connect using Pod IPs:

```text id="r5x1n"
http://10.1.0.5
```

communication breaks when Pod changes.

---

# Solution: Kubernetes Service

A Service provides a stable virtual IP.

Example:

```text id="t8n4q"
Service IP = 10.96.0.10
```

Pods behind the service may change, but the Service IP remains stable.

Applications always communicate through the Service.

---

# Architecture

```text id="d4p7m"
Client
   ↓
Kubernetes Service
   ↓
Pods
```

---

# Example Scenario

Suppose you have:

```text id="n9x2r"
3 backend pods
```

```text id="s3v8k"
backend-pod-1
backend-pod-2
backend-pod-3
```

A Service exposes them as:

```text id="u6m1p"
backend-service
```

Applications use:

```text id="w2q5n"
http://backend-service
```

instead of Pod IPs.

---

# What Problems Services Solve

| Problem                | Solution by Service             |
| ---------------------- | ------------------------------- |
| Pod IP changes         | Stable virtual IP               |
| Pod scaling            | Automatic load balancing        |
| Service discovery      | DNS names                       |
| Internal communication | Stable networking               |
| External exposure      | NodePort/LoadBalancer           |
| High availability      | Traffic distributed across pods |

---

# Kubernetes Networking Without Service

```text id="x8m4q"
Frontend Pod
    ↓
10.1.0.7
```

If backend pod restarts:

```text id="v5n9k"
Backend Pod IP changes
```

Connection fails.

---

# Kubernetes Networking With Service

```text id="f7x3m"
Frontend Pod
    ↓
backend-service
    ↓
Backend Pods
```

Service automatically routes traffic.

---

# Service Discovery

Kubernetes automatically creates DNS names.

Example:

```text id="t1m8r"
http://ai-case-summarization
```

or fully qualified:

```text id="r4q7v"
http://ai-case-summarization.aml.svc.cluster.local
```

---

# Kubernetes Service Types

There are 4 major service types.

---

# 1. ClusterIP (Default)

## What It Does

Exposes service only INSIDE the cluster.

---

## Architecture

```text id="p6m2x"
Pods inside cluster
        ↓
ClusterIP Service
        ↓
Backend Pods
```

---

## Example YAML

```yaml id="c9v4k"
apiVersion: v1
kind: Service
metadata:
  name: backend-service
spec:
  type: ClusterIP
  selector:
    app: backend
  ports:
    - port: 80
      targetPort: 8080
```

---

## Use Cases

* Internal APIs
* Database services
* Microservice communication

---

## Example Access

```text id="w3n8q"
http://backend-service
```

---

# 2. NodePort

## What It Does

Exposes service externally through node IP + port.

---

## Architecture

```text id="m5q2r"
Browser
   ↓
NodeIP:30000
   ↓
NodePort Service
   ↓
Pods
```

---

## Example YAML

```yaml id="n7p1v"
apiVersion: v1
kind: Service
metadata:
  name: app-nodeport
spec:
  type: NodePort
  selector:
    app: myapp
  ports:
    - port: 80
      targetPort: 8080
      nodePort: 30000
```

---

## Access Example

```text id="u2m6x"
http://localhost:30000
```

---

## NodePort Range

Default:

```text id="r9k3m"
30000–32767
```

---

## Use Cases

* Local development
* Testing
* Simple external exposure

---

# 3. LoadBalancer

## What It Does

Creates external cloud load balancer.

---

## Architecture

```text id="x4v8q"
Internet
    ↓
Cloud Load Balancer
    ↓
Service
    ↓
Pods
```

---

## Example YAML

```yaml id="k1m5r"
apiVersion: v1
kind: Service
metadata:
  name: app-loadbalancer
spec:
  type: LoadBalancer
  selector:
    app: myapp
  ports:
    - port: 80
      targetPort: 8080
```

---

## Cloud Providers

Works automatically on:

* AWS
* Azure
* GCP

---

## Creates

* Public IP
* External Load Balancer
* Routing rules

---

## Use Cases

* Production applications
* Public APIs
* Websites

---

# 4. ExternalName

## What It Does

Maps service to external DNS.

---

## Example YAML

```yaml id="d7v2p"
apiVersion: v1
kind: Service
metadata:
  name: external-db
spec:
  type: ExternalName
  externalName: mydatabase.amazonaws.com
```

---

## Use Cases

* External databases
* Third-party APIs

---

# Important Service Concepts

---

# Selector

Service identifies pods using labels.

Example:

```yaml id="f2m8q"
selector:
  app: backend
```

This means:

```text id="y6n4v"
All pods with label app=backend
```

become part of service.

---

# Port vs TargetPort

Example:

```yaml id="u5q9r"
ports:
  - port: 80
    targetPort: 8080
```

| Field      | Meaning        |
| ---------- | -------------- |
| port       | Service port   |
| targetPort | Container port |

---

# ClusterIP

Every Service gets internal IP:

```text id="s8m2x"
10.x.x.x
```

Only reachable inside cluster.

---

# Endpoints

Services automatically track pod IPs.

Check:

```bash id="t4v7m"
kubectl get endpoints
```

---

# Load Balancing

Services distribute traffic across pods.

Example:

```text id="m1q5n"
Request 1 → Pod A
Request 2 → Pod B
Request 3 → Pod C
```

---

# DNS in Kubernetes

Kubernetes automatically creates DNS entries.

Example:

```text id="p7m3x"
service-name.namespace.svc.cluster.local
```

---

# Real Example

Suppose:

```text id="u8k2v"
Frontend App
Backend API
Database
```

---

## Backend Service

```yaml id="d3n9q"
kind: Service
metadata:
  name: backend-api
```

Frontend calls:

```text id="j4m7r"
http://backend-api
```

instead of IPs.

---

# Difference Between Service and Ingress

| Service           | Ingress             |
| ----------------- | ------------------- |
| Exposes pods      | Routes HTTP traffic |
| Layer 4           | Layer 7             |
| Internal/external | Mostly external     |
| Stable networking | URL/domain routing  |

---

# Service Lifecycle

```text id="r6p1m"
Deployment creates Pods
        ↓
Service selects Pods
        ↓
Traffic routed to Pods
```

---

# Service Commands

---

# List Services

```bash id="m2v8q"
kubectl get svc
```

---

# Describe Service

```bash id="w5n1r"
kubectl describe svc my-service
```

---

# View YAML

```bash id="f8m4x"
kubectl get svc my-service -o yaml
```

---

# Delete Service

```bash id="x1q7n"
kubectl delete svc my-service
```

---

# Debugging Services

---

# Check Endpoints

```bash id="c9v2p"
kubectl get endpoints
```

---

# Verify Pod Labels

```bash id="s4m8r"
kubectl get pods --show-labels
```

---

# Test Service DNS

```bash id="p3v6x"
kubectl exec -it <pod-name> -- curl http://my-service
```

---

# Common Issues

| Issue                 | Cause                  |
| --------------------- | ---------------------- |
| No endpoints          | Selector mismatch      |
| Connection refused    | Wrong targetPort       |
| Service unreachable   | Pod not running        |
| NodePort inaccessible | Firewall/network issue |

---

# Service Best Practices

* Use ClusterIP for internal communication
* Use Ingress for HTTP routing
* Avoid NodePort in production
* Use labels consistently
* Keep services small and focused

---

# Kubernetes Service Summary

| Feature           | Purpose                 |
| ----------------- | ----------------------- |
| Stable IP         | Pods change IPs         |
| DNS               | Easy discovery          |
| Load balancing    | Traffic distribution    |
| Abstraction       | Decouple apps from pods |
| External exposure | NodePort/LoadBalancer   |

---

# Final Mental Model

```text id="n7x3m"
Pods are temporary
Services are stable
```

Applications should communicate through Services, not directly through Pod IPs.

---
