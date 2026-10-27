# Is the Kernel Always Running?

When we say:

> "The kernel is always running"

It does **NOT** mean:

- The kernel permanently occupies one CPU core  
- One CPU core is dedicated only to the kernel  

That is a common misunderstanding.

---

# What It Actually Means

It means:

> The kernel is always loaded in memory and ready to execute whenever needed.

It does **not** mean it continuously executes instructions.

---

# How CPU Time Is Shared

On each CPU core, at any moment, the core is either:

- Running **user mode code** (application thread)
- Running **kernel mode code**

There is no special “kernel-only” core.

All CPU cores can execute:

- User code
- Kernel code

Switching between them happens dynamically.

---

# Example Timeline (Single Core)
```css
Time →

User(P1) | Kernel(syscall) | User(P1) | Kernel(timer) | User(P2)
```


Explanation:

1. P1 runs in user mode  
2. P1 makes a system call → kernel runs  
3. Kernel returns → P1 continues  
4. Timer interrupt occurs → kernel runs  
5. Scheduler switches to P2 → user mode again  

The kernel runs only when needed.

---

# Where Is the Kernel Stored?

The kernel:

- Is loaded into RAM during boot
- Has protected memory regions
- Is mapped into every process (logically)
- Remains in memory until shutdown

But it is not constantly executing.

---

# Important Concept

The CPU does not belong to the kernel.

The CPU executes:

- User code most of the time
- Kernel code during:
  - System calls
  - Interrupts
  - Exceptions
  - Context switches

---

# Multi-Core Systems

If you have multiple CPU cores:

- Any core can enter kernel mode
- Multiple cores may execute kernel code at the same time
- There is no dedicated “kernel core” (unless specially configured)

---

# More Accurate Statement

Instead of saying:

"Kernel is always running"

A better statement is:

> The kernel is always active in memory and ready to run whenever hardware or software events require it.

---

# Final Conclusion

The kernel:

- Is always resident in memory
- Executes only when required
- Can run on any CPU core
- Shares CPU time with user applications