# DNS in Kubernetes - Complete Guide

## What is DNS?

**DNS (Domain Name System)** is a service that translates human-readable names into IP addresses.

Example:

```text
google.com
     ↓
142.250.193.14
```

Humans remember names:

```text
google.com
github.com
amazon.com
```

Computers communicate using:

```text
142.250.193.14
140.82.x.x
52.94.x.x
```

DNS performs the translation.

---

# Why DNS is Important in Kubernetes

Kubernetes Pods are **ephemeral**.

A Pod can be:

```text
Created
Stopped
Deleted
Recreated
```

When recreated, its IP address changes.

Example:

```text
Before Restart:
10.244.0.209

After Restart:
10.244.0.215
```

If applications communicate using Pod IPs:

```python
requests.get("http://10.244.0.209")
```

the application will break when the Pod restarts.

Instead Kubernetes provides stable Service names:

```python
requests.get("http://fastapi-service")
```

DNS resolves the Service name to the correct IP.

---

# CoreDNS

Kubernetes uses **CoreDNS** as its **DNS server**.

Verify:

```bash
kubectl cluster-info
```

Output:

```text
CoreDNS is running at:
https://127.0.0.1:6443/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy
```

CoreDNS runs as Pods inside:

```text
kube-system
```

namespace.

Check:

```bash
kubectl get pods -n kube-system
```

Example:

```text
coredns-7d8b6d5f5f-abcde
coredns-7d8b6d5f5f-fghij
```

---

# DNS Architecture

```text
Application
      │
      ▼
Service Name
      │
      ▼
CoreDNS
      │
      ▼
ClusterIP
      │
      ▼
Service
      │
      ▼
Endpoints
      │
      ▼
Pod
```

---

# Service DNS Resolution

Suppose we have:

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

Kubernetes assigns:

```text
ClusterIP:
10.96.45.123
```

CoreDNS creates:

```text
fastapi-service.default.svc.cluster.local
```

which resolves to:

```text
10.96.45.123
```

---

# DNS Name Structure

Format:

```text
<service-name>.<namespace>.svc.cluster.local
```

Example:

```text
fastapi-service.default.svc.cluster.local
```

Breakdown:

```text
fastapi-service   → Service Name

default           → Namespace

svc               → Service Domain

cluster.local     → Cluster Domain
```

---

# DNS Resolution Example

Application:

```python
requests.get("http://fastapi-service")
```

Resolution process:

```text
fastapi-service
        │
        ▼
CoreDNS
        │
        ▼
10.96.45.123
        │
        ▼
Service
```

This process is called:

```text
DNS Resolution
```

---

# Same Namespace DNS

Suppose:

```text
Namespace:
default
```

Service:

```text
fastapi-service
```

Inside a Pod in the same namespace:

```bash
curl http://fastapi-service
```

works because Kubernetes automatically expands:

```text
fastapi-service
```

to:

```text
fastapi-service.default.svc.cluster.local
```

---

# Cross Namespace DNS

Namespace:

```text
backend
```

Service:

```text
user-service
```

From a Pod in:

```text
default
```

namespace:

```bash
curl http://user-service
```

fails.

Use:

```bash
curl http://user-service.backend
```

or:

```bash
curl http://user-service.backend.svc.cluster.local
```

---

# Fully Qualified Domain Name (FQDN)

Every Service receives a complete DNS name:

```text
<service>.<namespace>.svc.cluster.local
```

Examples:

```text
fastapi-service.default.svc.cluster.local

user-service.backend.svc.cluster.local

database.production.svc.cluster.local
```

---

# Testing DNS Resolution

Create a temporary Pod:

```bash
kubectl run test-dns \
  --image=busybox \
  --restart=Never \
  --rm -it -- nslookup fastapi-service
```

Output:

```text
Server:    10.96.0.10
Address:   10.96.0.10

Name:      fastapi-service
Address:   10.96.45.123
```

Meaning:

```text
DNS Resolution Successful
```

---

# DNS Flow in Detail

Suppose:

```text
Service:
fastapi-service

ClusterIP:
10.96.45.123

Endpoint:
10.244.0.209:8000
```

Traffic flow:

```text
Application
      │
      ▼
fastapi-service
      │
      ▼
CoreDNS
      │
      ▼
10.96.45.123
      │
      ▼
Service
      │
      ▼
Endpoint
      │
      ▼
10.244.0.209:8000
      │
      ▼
Pod
```

---

# DNS vs Service vs Endpoint

## DNS

```text
fastapi-service
```

Human-friendly name.

---

## Service

```text
10.96.45.123
```

Stable ClusterIP.

---

## Endpoint

```text
10.244.0.209:8000
```

Actual Pod destination.

---

Relationship:

```text
DNS Name
     │
     ▼
Service IP
     │
     ▼
Endpoint
     │
     ▼
Pod
```

---

# DNS Records Automatically Created

When a Service is created:

```yaml
kind: Service
metadata:
  name: fastapi-service
```

Kubernetes automatically creates:

```text
fastapi-service.default.svc.cluster.local
```

No manual DNS configuration is required.

---

# Pod DNS

Pods also receive DNS entries.

Example:

```text
pod-name.namespace.pod.cluster.local
```

However, applications usually communicate through Services rather than Pod DNS records.

Recommended:

```text
Pod → Service
```

Not:

```text
Pod → Pod
```

---

# Common DNS Commands

## Resolve Service

```bash
nslookup fastapi-service
```

---

## Resolve Full DNS Name

```bash
nslookup fastapi-service.default.svc.cluster.local
```

---

## Check DNS Configuration

```bash
cat /etc/resolv.conf
```

Inside a Pod.

Example:

```text
search default.svc.cluster.local svc.cluster.local cluster.local
```

---

## Verify CoreDNS Pods

```bash
kubectl get pods -n kube-system
```

---

## Verify CoreDNS Service

```bash
kubectl get svc -n kube-system
```

Example:

```text
kube-dns
```

---

# Common DNS Issues

## Service Not Found

```bash
nslookup fastapi-service
```

Possible causes:

* Service does not exist
* Wrong namespace
* CoreDNS not running

---

## Wrong Namespace

```bash
curl http://user-service
```

fails.

Use:

```bash
curl http://user-service.backend
```

---

## CoreDNS Failure

Check:

```bash
kubectl get pods -n kube-system
```

Ensure CoreDNS Pods are healthy.

---

# Interview Questions

### What provides DNS inside Kubernetes?

```text
CoreDNS
```

---

### What is the DNS format for a Service?

```text
<service-name>.<namespace>.svc.cluster.local
```

---

### What does DNS resolve to?

```text
Service Name
      ↓
ClusterIP
```

---

### What command tests DNS resolution?

```bash
nslookup <service-name>
```

---

### Why use DNS instead of Pod IPs?

```text
Pod IPs change.

Service names remain stable.
```

---

# Quick Cheat Sheet

```text
CoreDNS
-------
Kubernetes DNS Server

Service DNS Format
------------------
<service>.<namespace>.svc.cluster.local

Example
-------
fastapi-service.default.svc.cluster.local

DNS Resolution
--------------
fastapi-service
      ↓
10.96.45.123

Routing
-------
10.96.45.123
      ↓
10.244.0.209:8000

Flow
----
Application
      ↓
DNS Name
      ↓
CoreDNS
      ↓
ClusterIP
      ↓
Service
      ↓
Endpoint
      ↓
Pod
```

# Interview One-Liner

```text
DNS in Kubernetes is provided by CoreDNS and is responsible for resolving Service names into stable ClusterIP addresses, allowing applications to communicate using names instead of changing Pod IPs.
```
