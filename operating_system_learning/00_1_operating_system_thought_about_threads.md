# OS Threads, Scheduling, and Python GIL — Notes

## 1. OS Awareness of Threads

### Thread States (OS-level)

The operating system explicitly tracks thread states:

- **Running** – currently executing on a CPU core  
- **Runnable (Ready)** – eligible to run, waiting in the run queue  
- **Blocked / Sleeping** – waiting for I/O, locks, or signals  
- **Terminated** – finished execution  

Only **runnable** threads are considered by the scheduler.

---

## 2. What Happens on a Blocking Network Call

1. A thread makes a blocking system call (e.g., `recv`, `read`)
2. The OS:
   - Marks the thread as **blocked**
   - Removes it from the run queue
   - Schedules another runnable thread immediately
3. When data arrives:
   - A hardware interrupt occurs
   - The OS wakes the blocked thread
   - The thread becomes **runnable** again

---

## 3. How Multiple Threads Execute Code

### Case 1: Multiple CPU Cores

- Each core can run **one thread at a time**
- With enough cores, threads can run **in parallel**

### Case 2: More Threads than Cores

- OS uses **time slicing (preemption)**
- Threads run for a short **time slice**
- A **context switch** happens
- Execution appears simultaneous (**concurrency**)

> One core = one running thread at a time

---

## 4. Runnable vs Blocked Threads

- **Runnable threads** compete for CPU
- **Blocked threads**:
  - Are removed from scheduling
  - Consume **zero CPU**

This is why blocking I/O improves CPU utilization.

---

## 5. What Is the GIL (Global Interpreter Lock)

The **GIL** is a mutex inside the **CPython interpreter** that allows only **one thread to execute Python bytecode at a time per process**.

**Important:**

- GIL is **not** an OS concept
- GIL exists **only in CPython**
- Python threads are **real OS threads**

---

## 6. OS vs Python: Responsibilities

| Layer | Manages | Knows About |
|-----|-------|------------|
| OS | Kernel threads | Runnable / blocked |
| Python (CPython) | Bytecode execution | GIL ownership |

The OS does **not** know about the GIL.

---

## 7. Example: 1 Process, 4 Threads, 8 Cores

### What the OS Sees

- 4 runnable kernel threads
- Can schedule them on up to 4 cores simultaneously

### What Python Allows

- Only 1 thread holds the GIL
- Only 1 thread executes Python code

### Result

- One core does useful Python work
- Other cores may run threads waiting for the GIL

---

## 8. Are Other Threads Wasting CPU?

### Short Answer

**Not really.** They usually sleep quickly.

### What “sleep” means

When a thread fails to acquire the GIL:

- CPython blocks it using OS primitives
  - e.g., mutex / condition variable / futex
- OS marks the thread as **not runnable**

The thread:
- Uses **zero CPU**
- Is **not scheduled at all**

This avoids busy waiting.

---

## 9. What Wakes Sleeping Threads

1. GIL holder releases the GIL
2. CPython signals a condition variable
3. OS wakes one waiting thread
4. Thread becomes runnable
5. Scheduler may run it on a CPU

---

## 10. Does Python Tell the OS Which Thread Is Runnable?

**No.**

### Important Distinction

- Python does **not** manage run queues
- Python does **not** label threads as runnable/unrunnable

Python only:
- Blocks threads on OS primitives
- Wakes threads via OS primitives

The OS infers runnability from this.

Python influences scheduling **indirectly** by blocking and waking threads.

---

## 11. Key Mental Model

- **OS** schedules threads onto CPUs  
- **Python** decides whether a thread can execute Python bytecode  

➡️ Two independent layers.

---

## 12. Why CPU-Bound Python Threads Don’t Scale

- Multiple threads compete for the GIL
- Only one executes Python code at a time
- Multiple cores remain underutilized

### Solutions

- `multiprocessing`
- Native extensions that release the GIL
- Languages without a GIL

---

## 13. Why I/O-Bound Threads Work Well

- Blocking I/O releases the GIL
- Other threads can run
- CPU stays productive

---

## 14. Final Summary

- OS is fully aware of thread states
- OS is not aware of the GIL
- Python threads are OS threads
- GIL restricts Python bytecode execution
- Waiting threads usually sleep, not spin
- Sleeping threads consume no CPU

---

## One-Line Takeaway

**The OS decides when threads run; Python decides whether they can execute Python code.**
