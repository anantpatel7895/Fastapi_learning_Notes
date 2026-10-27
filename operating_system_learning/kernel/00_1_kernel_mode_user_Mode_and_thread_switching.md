# Kernel Mode, User Mode, and Thread Switching (Disk Read Example)

## Question

While **P1–T1** is in kernel mode doing a disk read:

- Can the CPU switch to **P2–T2** in user mode?
- And later switch back to kernel mode when disk read is ready for P1–T1?

---

## Short Answer

Yes — but in a controlled and sequential way.

On a single CPU core:

- Only **one thread runs at a time**
- CPU is either in **user mode** or **kernel mode**
- Switching happens through the **scheduler and interrupts**

There is no parallel execution on one core.

---

# Step-by-Step Full Flow

## 1️⃣ P1–T1 Running in User Mode

P1–T1 executes:

```c
read(fd, buffer, size);
```

- CPU executes the **syscall instruction**
- CPU switches from user mode → kernel mode
- Kernel begins executing sys_read()

## 2️⃣ Kernel Needs Disk Data

If data is not in memory cache:
- Kernel sends request to **disk controller**
- Marks P1–T1 as WAITING (blocked)
- **Calls the scheduler**

Now:
- P1–T1 cannot continue
- CPU is free to run something else

3️⃣ Scheduler Picks P2–T2

Kernel:
- Saves P1–T1 state
- Selects P2–T2 from ready queue
- Loads P2–T2 state
- Returns to user mode

Now CPU is:
- In user mode
- Running P2–T2

So yes — CPU switches to another thread while P1 waits.

4️⃣ Disk Finishes Reading

Later:
- Disk hardware sends an interrupt
- CPU switches to kernel mode
- Kernel interrupt handler runs
- Kernel marks P1–T1 as READY
- P1–T1 is now eligible to run again.

5️⃣ When Does P1–T1 Resume?

Two possibilities:

Case A — Immediately

If scheduler chooses P1–T1:
- Context switch occurs
- CPU returns to user mode
- P1 resumes execution after read()

Case B — Later

If P2 still has time slice:
- Kernel returns to P2
- P1 waits in ready queue
- Scheduler runs P1 later

Important Clarifications
❌ What Does NOT Happen
- CPU does NOT run P1 and P2 simultaneously on one core
- CPU does NOT “pause kernel mode” and secretly run user code
- CPU does NOT mix execution randomly

Everything is:
- Sequential
- Controlled by scheduler
- Triggered by interrupts

🔑 Key Insight

Kernel mode is not owned by a process.

Kernel mode is simply a CPU privilege level.

When P1 blocks:
- CPU becomes free
- Scheduler selects another runnable thread
- That thread may run in user mode

When disk interrupt occurs:
- CPU enters kernel mode
- Kernel updates thread states
- Scheduler decides what runs next

Final Mental Model

CPU = One worker
Kernel mode = Supervisor room
User mode = Work desk

Flow:
- Worker enters supervisor room (syscall).
- Supervisor says: “You’re waiting for disk.”
- Worker switches to another task (P2).
- Disk rings bell (interrupt).
- Supervisor wakes P1.
- Scheduler decides when P1 resumes.

Final Conclusion

Yes:
- CPU switches to P2 while P1 waits for disk.
- When disk is ready, interrupt brings CPU into kernel mode.
- Kernel wakes P1.
- Scheduler decides when P1 runs again.

But:
- Only one thread runs at a time per core.
- Mode switches are controlled and sequential.