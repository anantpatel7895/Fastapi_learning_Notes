# Mode Switch vs Context Switch (Detailed Notes)

Understanding the difference between **mode switch** and **context switch** is critical in OS fundamentals.

They are often confused — but they are completely different concepts.

---

# 1️⃣ Mode Switch

## What Is It?

A **mode switch** happens when the CPU changes its privilege level:

- **User Mode → Kernel Mode**
- **Kernel Mode → User Mode**

The **same thread continues running**.

---

## Why Does It Happen?

Mode switches occur when:

- A system call is executed (`read()`, `socket()`, `write()`)
- A hardware interrupt occurs
- An exception happens (divide by zero, page fault)

---

## What Happens Internally?

When switching from user → kernel:

1. CPU saves minimal state (RIP, flags, etc.)
2. CPU switches privilege level
3. CPU jumps to kernel handler
4. Kernel executes
5. CPU executes `sysret` / `iret`
6. Returns to same thread in user mode

No scheduler involvement.

No thread replacement.

---

## Example

```python
sock = socket.socket()
```
```code
Flow:

User mode
↓
System call
↓
Kernel mode
↓
Return
↓
User mode (same thread continues)
```

Key Characteristics
- Very fast (hundreds of cycles)
- Same thread continues
- No scheduler involved
- No register swapping between threads

# 2️⃣ Context Switch
What Is It?
> A context switch happens when the CPU stops running one thread and starts running another.

Thread A → Thread B

## Why Does It Happen?
- hread blocks (e.g., waiting for network or disk)
- Time slice expires (timer interrupt)
- Higher-priority thread becomes ready
- Explicit yield

## What Happens Internally?
- CPU enters kernel mode
- OS scheduler runs
- Save registers of Thread A
- Store state in PCB
- Load registers of Thread B
- Load new page table (if different process)
- Resume execution of Thread B

This replaces execution context.