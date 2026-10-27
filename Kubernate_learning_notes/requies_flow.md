# Request Flow in Kubernetes + Traefik + FastAPI Architecture

## Overview

This document explains how an HTTP request travels from the browser to your FastAPI application running inside Kubernetes with Traefik Ingress Controller.

---

# Architecture Flow

```text
Browser/Postman
        ↓
DNS
(frml-dev.lb.azentio.net → 172.28.89.246)
        ↓
Load Balancer
        ↓
Traefik Ingress Controller
        ↓
Middleware (stripPrefix)
        ↓
Kubernetes Service
(ai-case-summarization:8010)
        ↓
Pod
(ai-case-summarization:8000)
        ↓
FastAPI Application
        ↓
Business Logic
        ↓
Database / External AI Service
        ↓
Response returns back
```

---

# Step-by-Step Detailed Request Flow

---

## 1. Browser Sends Request

Example request:

```http
GET https://framl-dev.lb.azentio.net/ai-case-summarization/case-summary/CASE-2026-79e259e2
```

The browser/Postman creates an HTTPS request.

Components involved:

- Browser / Postman
- HTTPS protocol
- DNS lookup

---

## 2. DNS Resolution

Browser resolves:

```text
framl-dev.lb.azentio.net
```

to:

```text
172.28.89.246
```

DNS Flow:

```text
Browser
   ↓
DNS Server
   ↓
Returns IP Address
```

Purpose:

- Converts domain name to IP address

---

## 3. Load Balancer Receives Request

The request reaches the Kubernetes Load Balancer.

Example:

```text
172.28.89.246
```

Purpose:

- Entry point to Kubernetes cluster
- Forwards traffic to Ingress Controller

---

## 4. Traefik Ingress Controller

Traefik receives the request.

Ingress configuration:

```yaml
host: framl-dev.lb.azentio.net
path: /ai-case-summarization
```

Traefik checks:

- Host matches?
- Path matches?

If matched:

```text
Request accepted
```

Otherwise:

```text
404 Not Found
```

---

# Ingress Example

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress

spec:
  ingressClassName: traefik

  rules:
  - host: framl-dev.lb.azentio.net

    http:
      paths:
      - path: /ai-case-summarization
        pathType: Prefix

        backend:
          service:
            name: ai-case-summarization
            port:
              number: 8010
```

---

## 5. Traefik Middleware (stripPrefix)

Middleware removes the prefix before forwarding request to application.

Incoming Request:

```text
/ai-case-summarization/health
```

After stripPrefix:

```text
/health
```

Middleware Example:

```yaml
apiVersion: traefik.io/v1alpha1
kind: Middleware

spec:
  stripPrefix:
    prefixes:
      - /ai-case-summarization
```

Purpose:

- Keeps FastAPI routes simple
- Avoids changing internal API paths

---

## 6. Kubernetes Service

Traefik forwards request to Kubernetes Service.

Service Example:

```yaml
apiVersion: v1
kind: Service

spec:
  selector:
    app: ai-case-summarization

  ports:
  - port: 8010
    targetPort: 8000
```

Flow:

```text
Service:8010
      ↓
Pod:8000
```

Purpose:

- Stable networking endpoint
- Load balances between pods

---

## 7. Pod Receives Request

Request reaches the Pod running FastAPI.

Container port:

```text
8000
```

Pod internally runs:

```text
uvicorn
```

Example:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 8. FastAPI Route Matching

FastAPI receives:

```http
GET /health
```

FastAPI checks routes:

```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

If route exists:

```text
200 OK
```

Otherwise:

```text
404 Not Found
```

---

## 9. Business Logic Execution

For business endpoint:

```text
/case-summary/CASE-2026-79e259e2
```

FastAPI calls:

```text
Case Summary Service
```

Flow:

```text
Request
   ↓
Router
   ↓
Service Layer
   ↓
Database Queries
   ↓
AI Service Calls
   ↓
Response Generation
```

---

## 10. Database Connection

Application connects to PostgreSQL.

Example:

```text
DB_HOST=172.27.36.250
```

Flow:

```text
Pod
 ↓
Internal Network
 ↓
PostgreSQL
```

---

## 11. External AI Service Call

Application calls external AI service.

Example:

```python
response = self.client.chat.completions.create(...)
```

Flow:

```text
Pod
 ↓
Internet / External Network
 ↓
AI Service
```

Current issue observed:

```text
httpx.ConnectTimeout
```

Meaning:

- Pod cannot connect to external AI endpoint
- Internal DB works
- External AI access failing

---

# Request/Response Complete Flow

```text
Browser
 ↓
DNS
 ↓
Load Balancer
 ↓
Traefik Ingress
 ↓
Middleware
 ↓
Kubernetes Service
 ↓
Pod
 ↓
FastAPI
 ↓
Business Logic
 ↓
Database / AI Service
 ↓
Response
 ↓
Browser
```

---

# Common Failure Points

| Component | Possible Issue |
|---|---|
| DNS | Domain not resolving |
| Ingress | Wrong path/host |
| Middleware | Incorrect stripPrefix |
| Service | Wrong targetPort |
| Pod | CrashLoopBackOff |
| FastAPI | Route missing |
| Database | Connection refused |
| External AI | Timeout |
| Readiness Probe | Pod not Ready |

---

# Your Current Working Components

| Component | Status |
|---|---|
| DNS | ✓ |
| Ingress | ✓ |
| Traefik | ✓ |
| Middleware | ✓ |
| Service | ✓ |
| Pod | ✓ |
| FastAPI | ✓ |
| Database | ✓ |
| External AI | ✗ Timeout |

---

# Important Kubernetes YAML Files

```text
k8s/
 ├── deployment.yaml
 ├── service.yaml
 ├── ingress.yaml
 ├── configmap.yaml
 ├── secret.yaml
 ├── hpa.yaml
 └── namespace.yaml
```

---

# Deployment Order

```text
1. namespace.yaml
2. configmap.yaml
3. secret.yaml
4. deployment.yaml
5. service.yaml
6. ingress.yaml
7. hpa.yaml
```

---

# Conclusion

Your Kubernetes deployment pipeline is functioning correctly.

The current problem exists specifically at:

```text
Pod
 ↓
External AI Service
```

The pod successfully handles:

- Ingress traffic
- FastAPI routes
- Database connectivity

But fails while connecting to external AI endpoint due to timeout/network issue.
