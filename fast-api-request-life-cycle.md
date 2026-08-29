# How FastAPI Handles Requests Internally

## Introduction

A common misunderstanding is that FastAPI magically handles thousands of requests simultaneously.

In reality, FastAPI relies on:

* An ASGI server (usually Uvicorn)
* Python's asyncio runtime
* An event loop
* Tasks (coroutines)

Understanding how these pieces work together explains why FastAPI can handle thousands of concurrent requests with only a small number of threads.

---

# High-Level Architecture

```text
Client Request
      │
      ▼
   Uvicorn
      │
      ▼
 Event Loop
      │
      ▼
 FastAPI Endpoint Task
      │
      ▼
 Response
```

The request first reaches Uvicorn.

Uvicorn then schedules the request handler to run inside the asyncio event loop.

The endpoint execution becomes an asyncio Task.

---

# Key Concept: Every Async Request Becomes a Task

Consider this endpoint:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def get_user():
    return {"user": "john"}
```

When a request arrives:

```http
GET /
```

Uvicorn creates a Task:

```python
Task(get_user())
```

The event loop executes that task.

When the endpoint finishes:

```python
return {"user": "john"}
```

the response is sent and the task is destroyed.

---

# What Happens When Multiple Requests Arrive?

Suppose three requests arrive simultaneously.

```text
Request #1
Request #2
Request #3
```

Uvicorn creates:

```text
Task 1
Task 2
Task 3
```

The event loop manages all three tasks.

```text
Event Loop
    │
    ├── Task 1
    ├── Task 2
    └── Task 3
```

The important point:

**All tasks run on the same thread.**

---

# The Event Loop Is the Scheduler

The event loop continuously performs:

```text
while True:

    check ready tasks

    run task

    if task hits await:
        suspend task

    run another task

    process I/O events

    repeat
```

The event loop decides which task runs next.

The operating system does not schedule individual coroutines.

The operating system only schedules threads.

---

# Example: Database Query

Consider:

```python
@app.get("/users")
async def users():
    result = await db.fetch(...)
    return result
```

Execution:

```text
Task starts
      │
      ▼
await db.fetch(...)
      │
      ▼
Task suspends
```

The task tells the event loop:

> "I cannot continue until the database responds."

The event loop removes the task from the ready queue.

---

# What Happens During the Wait?

While the database is working:

```text
Task A waiting for DB

Task B running

Task C running

Task D running
```

The thread is not blocked.

The event loop simply switches to other tasks.

---

# Database Response Arrives

Eventually:

```text
Database → Response Ready
```

The operating system notifies the event loop.

```text
OS
 │
 ▼
Event Loop
 │
 ▼
Task A becomes ready
```

The task is placed back into the ready queue.

```text
Ready Queue

Task A
Task C
Task D
```

The event loop eventually resumes Task A.

```python
result = await db.fetch(...)
```

now returns.

The function continues execution.

---

# Why Thousands of Requests Are Possible

Imagine 10,000 users.

Most requests are waiting for:

* Database responses
* HTTP APIs
* Redis
* Files
* WebSockets

While waiting:

```text
Task State = Suspended
```

Suspended tasks consume very little CPU.

The event loop only spends CPU time on tasks that are currently runnable.

This is why:

```text
1 Thread
1 Event Loop
10,000 Tasks
```

is realistic.

---

# Does Every Request Execute Simultaneously?

No.

Only one coroutine executes at a time inside a single event loop.

Example:

```text
Task 1 running

Task 1 hits await

Task 2 running

Task 2 hits await

Task 3 running
```

Execution is interleaved.

This is called:

## Concurrency

Not:

## Parallelism

---

# Concurrency vs Parallelism

## Concurrency

One thread.

```text
Task A
Task B
Task C
```

The event loop switches between them.

```text
A → B → C → A → B → C
```

Only one task runs at any instant.

---

## Parallelism

Multiple CPU cores.

```text
Core 1 → Task A
Core 2 → Task B
Core 3 → Task C
```

Tasks truly execute simultaneously.

---

# Why No Locks Are Usually Needed

In a single event loop:

```text
Only one coroutine executes at a time
```

A task can only lose control when it reaches:

```python
await
```

Because execution is cooperative:

```text
Run
 ↓
await
 ↓
Suspend
 ↓
Another task runs
```

many traditional thread synchronization problems disappear.

---

# What About CPU-Heavy Code?

Consider:

```python
@app.get("/")
async def bad():
    for i in range(10_000_000_000):
        pass
```

This code never reaches an await.

Therefore:

```text
Event Loop Blocked
```

No other task can run.

```text
Task A executing
Task B waiting
Task C waiting
Task D waiting
```

The entire server becomes unresponsive.

---

# Rule of Thumb

Good async work:

```python
await database_call()
await http_request()
await redis_call()
await websocket_receive()
```

Bad async work:

```python
large_cpu_calculation()
image_processing()
video_encoding()
machine_learning_inference()
```

CPU-heavy workloads should use:

* Multiple workers
* Multiprocessing
* Background job systems
* Separate compute services

---

# What Happens With Sync Endpoints?

Example:

```python
@app.get("/")
def sync_endpoint():
    time.sleep(5)
    return {}
```

This cannot run on the event loop.

Otherwise:

```text
time.sleep(5)
```

would block the entire server.

Instead:

```text
Request
   │
   ▼
Event Loop
   │
   ▼
Thread Pool
   │
   ▼
sync_endpoint()
```

The synchronous function executes in a worker thread.

---

# Async Endpoint vs Sync Endpoint

## Async

```python
@app.get("/")
async def endpoint():
    await db.fetch(...)
```

Execution:

```text
Request
  │
  ▼
Task
  │
  ▼
Event Loop
```

---

## Sync

```python
@app.get("/")
def endpoint():
    time.sleep(1)
```

Execution:

```text
Request
  │
  ▼
Thread Pool Worker
```

---

# WebSocket Connections

WebSockets behave differently.

```python
@app.websocket("/ws")
async def ws(socket):

    while True:
        data = await socket.receive_text()
        await socket.send_text(data)
```

The task may live for hours.

```text
Client Connected
       │
       ▼
Task Created
       │
       ▼
Receive
Send
Receive
Send
Receive
Send
...
```

Each connected WebSocket often corresponds to a long-lived task.

---

# Multi-Core Deployment

Running:

```bash
uvicorn app:app --workers 4
```

creates:

```text
Worker 1 → Event Loop 1
Worker 2 → Event Loop 2
Worker 3 → Event Loop 3
Worker 4 → Event Loop 4
```

Each worker is a separate process.

```text
CPU Core 1 → Worker 1
CPU Core 2 → Worker 2
CPU Core 3 → Worker 3
CPU Core 4 → Worker 4
```

Now requests can be processed in true parallelism.

---

# Complete Mental Model

```text
Operating System
        │
        ▼
    Process
        │
        ▼
     Thread
        │
        ▼
   Event Loop
        │
        ▼
 Thousands of Tasks
```

The operating system schedules:

```text
Threads
```

The event loop schedules:

```text
Coroutines / Tasks
```

FastAPI requests are typically represented as asyncio Tasks managed by the event loop.

This architecture is what allows FastAPI to handle thousands of concurrent I/O-bound requests efficiently with very few threads.
