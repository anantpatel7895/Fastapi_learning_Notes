# How Request Distribution Works in FastAPI, Uvicorn, and Nginx

## Introduction

When people say:

> "FastAPI can handle thousands of requests."

they often imagine FastAPI itself distributing requests across threads or CPUs.

In reality, request distribution happens at multiple layers:

```text
Client
  │
  ▼
Nginx (optional)
  │
  ▼
Operating System
  │
  ▼
Uvicorn Workers
  │
  ▼
Event Loops
  │
  ▼
Tasks (Requests)
```

Each layer has a different responsibility.

---

# The Complete Request Journey

Consider a production deployment:

```text
Internet
   │
   ▼
Nginx
   │
   ▼
Uvicorn Workers
   │
   ▼
FastAPI
```

A request travels through:

```text
Browser
   │
   ▼
TCP Connection
   │
   ▼
Nginx
   │
   ▼
Uvicorn Worker
   │
   ▼
Event Loop
   │
   ▼
Request Task
   │
   ▼
FastAPI Endpoint
   │
   ▼
Response
```

---

# Single Worker Architecture

Starting Uvicorn:

```bash
uvicorn app:app
```

creates:

```text
1 Process
1 Thread
1 Event Loop
Many Tasks
```

Architecture:

```text
                    Requests
                        │
                        ▼
                Uvicorn Process
                        │
                        ▼
                  Event Loop
                        │
      ┌─────────────────┼─────────────────┐
      ▼                 ▼                 ▼
   Task 1           Task 2           Task 3
```

Every request becomes a Task.

Example:

```text
Request A → Task A
Request B → Task B
Request C → Task C
```

The event loop schedules those tasks.

---

# Multiple Worker Architecture

Production systems usually run:

```bash
uvicorn app:app --workers 4
```

This creates:

```text
Worker 1
Worker 2
Worker 3
Worker 4
```

Each worker is:

```text
Separate Process
Separate Memory
Separate Event Loop
Separate Task Queue
```

Architecture:

```text
               Port 8000
                    │
                    ▼
          Operating System (does load balancing)
                    │
       ┌────────────┼────────────┐
       ▼            ▼            ▼
   Worker 1     Worker 2     Worker 3
       │            │            │
   Event Loop   Event Loop   Event Loop
       │            │            │
     Tasks        Tasks        Tasks
```

---

# Who Chooses the Worker?

A very common misconception:

> Uvicorn distributes requests between workers.

Not exactly.

The operating system does.

The workers all wait for incoming connections on the same listening socket.

Example:

```text
Worker 1 waiting
Worker 2 waiting
Worker 3 waiting
Worker 4 waiting
```

New connection arrives:

```text
Client
  │
  ▼
Port 8000
```

The operating system wakes one worker.

Example:

```text
Request 1 → Worker 2
Request 2 → Worker 4
Request 3 → Worker 1
Request 4 → Worker 2
```

The exact strategy depends on:

* Linux kernel
* Socket configuration
* Process state
* Scheduling decisions

---

# What Happens Inside a Worker?

Suppose Request 3 reaches Worker 1.

Worker 1 creates:

```python
Task(endpoint())
```

Now:

```text
Worker 1

Event Loop
    │
    ├── Task A
    ├── Task B
    ├── Task C
    └── Task D
```

The event loop manages all tasks within that worker.

Important:

```text
Worker 1 cannot access Worker 2 tasks.
Worker 2 cannot access Worker 3 tasks.
```

Each process is isolated.

---

# Request Distribution Example

Assume:

```text
4 Workers
10 Requests
```

Possible distribution:

```text
Worker 1
 ├── Request 1
 ├── Request 5
 └── Request 9

Worker 2
 ├── Request 2
 ├── Request 6
 └── Request 10

Worker 3
 ├── Request 3
 └── Request 7

Worker 4
 ├── Request 4
 └── Request 8
```

Inside Worker 1:

```text
Request 1 → Task 1
Request 5 → Task 2
Request 9 → Task 3
```

The worker's event loop schedules them.

---

# Connection Distribution vs Request Distribution

A critical distinction:

Most systems distribute **connections**, not individual requests.

Example:

```text
Browser
   │
   ├── Request 1
   ├── Request 2
   └── Request 3
```

All requests use the same TCP connection.

If the connection is assigned to Worker 2:

```text
Connection
     │
     ▼
Worker 2
```

then:

```text
Request 1 → Worker 2
Request 2 → Worker 2
Request 3 → Worker 2
```

The connection stays attached to that worker.

---

# Keep-Alive Connections

Modern HTTP uses persistent connections.

Instead of:

```text
Request
Disconnect

Request
Disconnect

Request
Disconnect
```

the browser does:

```text
Connect Once

Request
Request
Request
Request
```

Benefits:

* Lower latency
* Less TCP overhead
* Fewer TLS handshakes
* Better throughput

The worker owning the connection typically handles all requests on that connection.

---

# Why Nginx Is Usually Added

Although Uvicorn can serve traffic directly:

```text
Internet
   │
   ▼
Uvicorn
```

production systems usually use:

```text
Internet
   │
   ▼
Nginx
   │
   ▼
Uvicorn
```

Reasons:

### SSL/TLS Termination

Nginx handles HTTPS.

```text
Client HTTPS
      │
      ▼
Nginx
      │
      ▼
HTTP
      │
      ▼
Uvicorn
```

Uvicorn receives plain HTTP internally.

---

### Reverse Proxy

Nginx forwards requests:

```text
Client
   │
   ▼
Nginx
   │
   ▼
127.0.0.1:8000
```

The application is not directly exposed to the internet.

---

### Static File Serving

Nginx serves:

```text
CSS
JavaScript
Images
Videos
```

without involving FastAPI.

Example:

```text
/logo.png
```

is returned directly by Nginx.

FastAPI never sees the request.

---

### Compression

Nginx can compress responses:

```text
JSON
HTML
CSS
JavaScript
```

using:

```text
gzip
brotli
```

reducing bandwidth.

---

### Rate Limiting

Nginx can block abuse.

Example:

```text
100 requests/sec
```

allowed.

```text
10,000 requests/sec
```

blocked.

Protection happens before requests reach FastAPI.

---

### Load Balancing

One of Nginx's most important features.

---

# Nginx Load Balancing

Imagine:

```text
Server A
Server B
Server C
```

running FastAPI.

```text
FastAPI A
FastAPI B
FastAPI C
```

Nginx can distribute traffic:

```text
                    Nginx
                       │
         ┌─────────────┼─────────────┐
         ▼             ▼             ▼
      Server A      Server B      Server C
```

---

# Round Robin

Default strategy:

```text
Request 1 → Server A
Request 2 → Server B
Request 3 → Server C
Request 4 → Server A
Request 5 → Server B
Request 6 → Server C
```

Traffic is distributed evenly.

---

# Least Connections

Nginx can choose the least busy server.

Example:

```text
Server A → 500 connections
Server B → 100 connections
Server C → 50 connections
```

New request:

```text
Request → Server C
```

because it has the fewest active connections.

---

# Sticky Sessions

Sometimes requests from the same user should always reach the same backend.

Example:

```text
User A → Server 1
User A → Server 1
User A → Server 1
```

This is useful when session data is stored locally.

---

# Production Architecture Example

A common deployment:

```text
Internet
   │
   ▼
Nginx
   │
   ▼
Load Balancer
   │
   ▼
Server
   │
   ├── Uvicorn Worker 1
   ├── Uvicorn Worker 2
   ├── Uvicorn Worker 3
   └── Uvicorn Worker 4
```

Internally:

```text
Worker 1
 └── Event Loop
      └── Thousands of Tasks

Worker 2
 └── Event Loop
      └── Thousands of Tasks

Worker 3
 └── Event Loop
      └── Thousands of Tasks

Worker 4
 └── Event Loop
      └── Thousands of Tasks
```

---

# Scaling Beyond One Server

Large systems add more machines.

```text
                 Nginx
                    │
     ┌──────────────┼──────────────┐
     ▼              ▼              ▼
 Server A       Server B       Server C
     │              │              │
  Workers        Workers        Workers
```

Now Nginx distributes requests between servers.

The operating system on each server distributes connections among workers.

Each worker's event loop schedules tasks.

---

# Final Mental Model

Think of request distribution as a hierarchy:

```text
Nginx
  │
  ▼
Server Selection
  │
  ▼
Operating System
  │
  ▼
Worker Selection
  │
  ▼
Event Loop
  │
  ▼
Task Selection
  │
  ▼
FastAPI Endpoint
```

Responsibilities:

| Layer            | Responsibility                                  |
| ---------------- | ----------------------------------------------- |
| Nginx            | Distribute traffic between servers              |
| Operating System | Distribute connections between worker processes |
| Uvicorn Worker   | Accept connection and create request tasks      |
| Event Loop       | Schedule and resume tasks                       |
| FastAPI          | Execute endpoint code                           |
| Endpoint         | Generate response                               |

This layered design is why a FastAPI deployment can efficiently handle tens of thousands of concurrent connections while keeping each individual worker single-threaded and lightweight.
