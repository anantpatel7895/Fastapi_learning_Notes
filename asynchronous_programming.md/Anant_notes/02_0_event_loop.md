# What Is the Event Loop?

The event loop is simply: **A single-threaded infinite loop that repeatedly**
- checks which async tasks are ready
- resumes them
- handles await points
- manages timers and I/O events
- sleeps efficiently
- repeats
- It manages the execution of all asynchronous functions.

# 1. ONE THREAD → ONE EVENT LOOP → MANY TASKS
- 1 physical thread
- 1 running event loop
- Unlimited async tasks (100, 1,000, 100k)


# 2. Why only 1 thread?
Because async uses cooperative multitasking:
- tasks voluntarily suspend themselves at await
- event loop switches to another task
- no two tasks run at the same time
- no parallel CPU execution
- no race conditions
- no need for locks

Think of it like:
```rust
task --> await --> event loop → other task
```

### No OS-level context switching.

# 3. Event Loop Internals in This Configuration

The loop has internal queues:

- ✔ Ready queue
- ✔ I/O wait list
- ✔ Timers
- ✔ Callbacks
- Scheduled functions (e.g., call_soon, call_later).

# 5. What does “many tasks” mean in practice?

You can have:
- 10 running HTTP requests
- 100 DB queries
- 500 websocket connections
- 5,000 Redis operations
- 100,000 sleeping timers
All running "concurrently" — but never in parallel.
The loop switches between tasks so fast that it looks like concurrency.

# 6. Why does this scale so well?

Because:

## ❌ Threads:
- switching is expensive
- each thread uses 1MB stack
- 10,000 threads = 10GB memory
- locking needed

## ✔ Coroutines:
- switching is cheap
- each coroutine is a few KB
- 10,000 coroutines = maybe 5–20MB total
- no locks needed

- This is why FastAPI + asyncio can serve 30,000 connections with 1 thread.

> each HTTP request is a coroutine, not a thread.

# 7. Final Summary

| Component          | Meaning                                         |
| ------------------ | ----------------------------------------------- |
| **One Thread**     | The entire async runtime uses **1 CPU thread**. |
| **One Event Loop** | Single scheduler running in that thread.        |
| **Many Tasks**     | Thousands of coroutines interleaving via await. |
| **Concurrency?**   | YES (I/O concurrency)                           |
| **Parallel CPU?**  | NO (use multiprocessing)                        |
