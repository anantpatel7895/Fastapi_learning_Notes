# Process (Detailed Explanation)

## What Is a Process?

A **process** is:

> A program that is currently executing.

Important distinction:

- **Program** → Passive file stored on disk (e.g., `python`, `nginx`, `myapp`)
- **Process** → Active running instance of that program in memory

If you open the same application multiple times:
- 1 program on disk
- Multiple processes in memory

---

# Components of a Process

A process consists of:

- Code
- Data
- Heap
- Stack
- CPU Registers (Execution Context)
- Kernel Metadata (PCB)

These exist partly in **user space** and partly in **kernel space**.

---

## 1️⃣ Code Segment (Text Segment)

What it is:

- Compiled machine instructions
- Usually read-only
- Loaded from executable file

Contains:

- `main()` function
- All other functions
- Program logic

Why read-only?

- Prevents accidental modification
- Improves security
- Can be shared between processes running same program

---

## 2️⃣ Data Segment

Stores global and static variables.

### (a) Initialized Data

```c
int counter = 10;
```

Stored in executable and loaded into memory.

### (b) Uninitialized Data (BSS)
```
int counter;
```

Not stored in executable.
Initialized to 0 when process starts.

## 3️⃣ Heap

Used for dynamic memory allocation.

Allocated using:
- malloc()
- new

Example:
```c
int *p = malloc(100);
```

Properties:
- Grows upward in memory
- Managed by memory allocator
- Shared among all threads of the process
- Can expand via system calls (brk, mmap)

## 4️⃣ Stack

Each thread has its own stack.

Used for:
- Function calls
- Local variables
- Return addresses
- Function parameters

Example:
void foo() {
    int x = 5;
}

x lives on stack.

Properties:
- Grows downward (usually)
- Automatically managed
- Limited size
- Very fast access

Each function call creates a new stack frame.

## 5️⃣ CPU Registers (Execution Context)

Registers are inside the CPU core.

Include:
- Program Counter (PC / RIP)
- Stack Pointer (SP)
- General-purpose registers
- Flags register

When process runs:
- CPU holds its state in registers.
- During context switch:
- OS saves CPU registers into PCB
- Loads registers of next process

This allows process to resume exactly where it stopped.

## 6️⃣ Kernel Metadata (Process Control Block - PCB)

Stored in kernel space.

Contains:
- Process ID(PID)
- Process state (READY, RUNNING, WAITING)
- Scheduling priority
- CPU usage statistics
- Page table pointer
- Open file descriptors
- Parent process ID (PPID)
- Security credentials or User ID (UID)

PCB is how the kernel tracks and manages the process.

### Memory Layout of a Process (Conceptual)

```code
Low Address
--------------------------------
| Code (Text)                 |
--------------------------------
| Initialized Data            |
--------------------------------
| BSS (Uninitialized Data)    |
--------------------------------
| Heap (grows upward)         |
--------------------------------
|                             |
|         Free Space          |
|                             |
--------------------------------
| Stack (grows downward)      |
--------------------------------
High Address
```

> Kernel space is separate and protected.

### Process States

A process can be:
- NEW
- READY
- RUNNING
- WAITING (Blocked)
- TERMINATED

Kernel tracks state using PCB.

### Process vs Thread

Process:
- Has its own virtual address space
- Own resources

Thread:
- uns inside a process
- Shares heap and data
- Has its own stack and registers

# Final Definition

A process is:
> A protected virtual address space (code, data, heap, stack) combined with an execution context (CPU registers) and a kernel-managed control structure (PCB).