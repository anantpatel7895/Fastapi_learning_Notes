# What a Gunicorn “worker” actually is

By default:
> 1 Gunicorn worker = 1 OS process

Each worker process:
- Has its own memory
- Has its own Python interpreter
- Has its own GIL
- May contain one or more threads

# Common Gunicorn Worker Types (Detailed)

This document explains **Gunicorn worker types** at a deeper level, focusing on:
- What each worker type is
- How requests are handled
- CPU core usage
- Pros / cons
- When to use each
- A clear mental model

---

## 1️⃣ `sync` Workers (Default)

### What it is
- **1 worker = 1 OS process**
- **1 thread per worker**
- Handles **one request at a time**

```arduino
Worker (process)
└── Main thread
└── Request A
```


---

### Request Handling
1. Accept request
2. Execute Python code
3. Block on DB / network / disk
4. Finish response
5. Handle next request

⛔ While blocked, the worker cannot do anything else.

---

### CPU Behavior
- Uses **1 CPU core** while executing
- When blocked on I/O, CPU can be used by other workers

---

### Pros
- Simple and predictable
- No concurrency bugs
- Good for CPU-heavy workloads

---

### Cons
- Poor concurrency
- Needs many workers for I/O-heavy apps

---

### When to Use
- CPU-bound workloads
- Simple APIs
- Low-to-medium traffic

---

### Mental Model
> One worker = one person doing one task from start to finish.

---

## 2️⃣ `gthread` Workers (Threaded Workers)

### What it is
- **1 worker = 1 process**
- **Multiple OS threads per worker**
- Threads share memory and the Python GIL

```arduino
├── Thread 1 → Request A
├── Thread 2 → Request B
└── Thread 3 → Request C
```


---

### Request Handling
- Threads can block independently
- Multiple requests can be in progress
- Only one thread executes Python bytecode at a time (GIL)

---

### CPU Behavior
- GIL limits true parallelism
- Threads help overlap I/O
- Good if work happens in C extensions

---

### Pros
- Lower memory usage than many processes
- Good for I/O-heavy workloads
- Simpler than async

---

### Cons
- GIL limits CPU scaling
- Risk of race conditions / deadlocks

---

### When to Use
- DB-heavy or network-heavy APIs
- When memory is constrained

---

### Mental Model
> One worker with many hands, but only one brain.

---

## 3️⃣ `gevent` / `eventlet` Workers (Greenlets)

### What it is
- **1 worker = 1 process**
- **Single OS thread**
- Many user-space coroutines (greenlets)

```arduino
Worker
└── Event loop
├── Greenlet A
├── Greenlet B
└── Greenlet C
```


---

### Request Handling
- Cooperative multitasking
- Context switch happens only on I/O
- Blocking calls can freeze the entire worker

---

### CPU Behavior
- Uses 1 CPU core per worker
- Excellent I/O overlap
- Poor for CPU-heavy tasks

---

### Pros
- High concurrency
- Low memory footprint
- Fast for network I/O

---

### Cons
- Requires monkey patching
- Debugging is harder
- Blocking code breaks everything

---

### When to Use
- High-concurrency services
- Long-polling / chat / streaming
- External API-heavy workloads

---

### Mental Model
> One person juggling many tasks, switching only when waiting.

---

## 4️⃣ `uvicorn` Workers (ASGI / Async)

### What it is
- **1 worker = 1 process**
- Async event loop (`asyncio`)
- Uses `async/await`

```arduino
Worker Process
 ├── Main Thread
 │    └── Event Loop (async endpoints run here) 
 │
 └── Thread Pool (number of threads = min(32, cpu core + 4))
      ├── Thread 1 → sync endpoint
      ├── Thread 2 → sync endpoint
      ├── Thread 3 → sync endpoint
      └── ...

```

### ⚙️ 2. How to set threadpool size in FastAPI

You can override it when your app starts.

✅ Option A — Set via code (recommended)

```python
import asyncio
from fastapi import FastAPI
from concurrent.futures import ThreadPoolExecutor

app = FastAPI()

@app.on_event("startup")
async def configure_threadpool():
    loop = asyncio.get_running_loop()
    executor = ThreadPoolExecutor(max_workers=50)
    loop.set_default_executor(executor)
```

> Now each worker will use 50 threads instead of default.
> If you run 4 workers → total threads = 200.

---

### Request Handling
- Non-blocking by design
- Concurrency via `await`
- Blocking code must be avoided

---

### CPU Behavior
- Uses 1 CPU core per worker
- Efficient I/O overlap
- CPU-heavy tasks still block

---

### Pros
- Modern async model
- No monkey patching
- Excellent ecosystem (FastAPI, Starlette)

---

### Cons
- Requires async code discipline
- Blocking calls kill scalability

---

### When to Use
- Modern APIs
- WebSockets
- Streaming responses
- High I/O concurrency

---

### Mental Model
> One worker runs a smart scheduler that switches tasks only when needed.

---

## 5️⃣ Worker Count vs CPU Cores (Rules of Thumb)

### Sync Workers
> workers = CPU cores * 2 + 1


### Async / gevent / uvicorn
> workers = CPU cores


> Threads and async increase **concurrency**, not CPU power.

---

## 6️⃣ Quick Comparison Table

| Worker Type | Processes | Threads | GIL Impact | Best For |
|------------|----------|--------|-----------|----------|
| sync | Many | 1 | No | CPU-bound |
| gthread | Few | Many | Yes | I/O-heavy |
| gevent | Few | 1 | No | High concurrency |
| uvicorn | Few | 1 | No | Modern async APIs |

---

## 7️⃣ One Sentence to Remember
> Processes give CPU parallelism, threads give I/O overlap, async gives scalable concurrency.

# Relationship summary (memorize this)

```arduino
Machine
 └── CPU cores
      └── OS threads
           └── Processes (Gunicorn workers)
                └── Threads (optional)
                     └── Python code
```