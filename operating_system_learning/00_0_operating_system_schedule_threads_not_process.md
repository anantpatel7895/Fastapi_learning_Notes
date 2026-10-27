# Important: OS schedules threads, not processes

Even if you think in terms of processes:
- OS really schedules kernel threads
- A process may have:
    - 1 thread → fully blocked
    - Many threads → others may still run


Yes. When a thread makes a blocking network call, the OS puts it to sleep and immediately schedules another runnable thread/process on the CPU. When the network response arrives, the OS wakes the thread via interrupt and it becomes runnable again.

# OS Schedules Threads, Not Processes — Explained

## ✅ What does the OS actually schedule?

The operating system scheduler assigns CPU time to **threads**, not to processes.

- **Process** = resource container  
  - Own memory (heap, stack space)
  - File descriptors
  - Sockets
  - Code segment

- **Thread** = unit of execution  
  - Program counter
  - Registers
  - Stack

So the scheduler queue looks like:

- Thread A1 (from Process A)
- Thread B1 (from Process B)
- Thread A2 (from Process A)
- Thread C1 (from Process C)

Not like:

- Process A
- Process B
- Process C

---

## ✅ What does "1 thread → fully blocked" mean?

If a process has only **one thread**, and that thread makes a blocking call:
```ngnix
Process P:
Thread T1 → waiting for DB
Thread T2 → handling another request
Thread T3 → doing computation
```


Then:

- OS blocks only T1
- T2 and T3 are still **RUNNABLE**
- Process continues executing using those threads

So blocking in one thread does **not stop the whole process**.

---

## ❗ Important: OS never blocks a process — it blocks threads

People often say:

> "Process is blocked"

But technically:

> **All threads inside that process are blocked**

Only then does the process appear blocked.

---

## 🔥 Why this matters for servers

### 🟥 Single-threaded servers (event loop model)

Examples:
- Node.js (one main event loop)
- Python async apps with one worker

If that single thread does blocking work:

- Whole server freezes
- No other requests can be handled

That is why:
- Blocking DB drivers
- time.sleep()
- sync HTTP calls

are dangerous in async servers.

---

### 🟩 Multi-threaded servers

Examples:
- Java Tomcat
- Gunicorn with threads

If some threads block:

- Other threads can still run
- Server continues serving traffic

But too many threads cause:
- High memory usage
- Heavy context switching

---

## ✅ Multi-process vs Multi-thread model

### Multi-process model

Example: Gunicorn with 4 workers
```ngnix
P1 → Thread T1
P2 → Thread T1
P3 → Thread T1
P4 → Thread T1
```


OS schedules:

- P1.T1
- P2.T1
- P3.T1
- P4.T1

Blocking in one process does **not** affect others.

---

### Multi-thread model

Example: Java server

```ngnix
Process P:
T1, T2, T3, ... T200
```


OS schedules all threads across CPU cores.

Threads share memory → faster communication.

---

## 🧠 Why OS schedules threads instead of processes

Because:

- **Threads are actual execution units**
- Each has its own CPU state
- Processes only own resources

So kernel design:

> Thread = schedulable entity  
> Process = resource container

---

## ✅ Simple analogy

### Process = Office  
### Thread = Employees

If office has:

### 🟥 1 employee
If he is on lunch → office stops

### 🟩 10 employees
If 2 are on lunch → others still work

Manager (OS) assigns work to employees, not offices.

---

## 🔗 Connection to FastAPI / Uvicorn

Typical production setup:

- Multiple **worker processes**
- Each worker has:
  - One event-loop thread
  - Thread pool for blocking tasks

So:

- Blocking inside async endpoint → blocks that worker
- Other workers still serve requests

That is why we use:

- Async I/O
- Multiple workers

Together.

---

## ✅ Final takeaway

When you hear:
> "Process is blocked"

What actually happened is:
> **All threads of that process are blocked, and OS schedules only threads, not processes.**

