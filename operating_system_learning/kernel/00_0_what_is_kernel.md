# What Is a Kernel?

The **kernel** is the core program of an operating system.

It is:

> A large, privileged software program that runs in memory and manages hardware and system resources.

It is **NOT hardware**.

It is **software (code)** that directly controls hardware.

---

# Is Kernel Code or Hardware?

✅ Kernel = Software (compiled binary code)  
❌ Kernel ≠ Hardware  

The kernel is written mostly in:

- C
- C++
- Assembly (low-level parts)

It is compiled into a binary file and loaded into memory during system boot.

Example:
- Linux kernel → compiled into `vmlinuz`
- Windows kernel → part of `ntoskrnl.exe`

---

# Where Does the Kernel Run?

Modern CPUs have privilege levels:

| Mode | Who Runs Here |
|------|---------------|
| User Mode | Applications |
| Kernel Mode | Kernel |

The kernel runs in **kernel mode (ring 0)**, which has:

- Full memory access
- Full hardware control
- Ability to execute privileged instructions

Applications run in restricted user mode.

---

# What Is Inside the Kernel?

The kernel is not just one function.

It is a large structured system containing:

---

## 1️⃣ Process & Thread Scheduler

- Creates processes
- Schedules threads
- Performs context switching
- Maintains ready/waiting queues

This controls CPU sharing.

---

## 2️⃣ Memory Manager

- Allocates RAM
- Manages virtual memory
- Handles page tables
- Handles page faults
- Controls memory isolation

Prevents programs from corrupting each other.

---

## 3️⃣ File System Layer

- Manages files and directories
- Handles open, read, write
- Implements Virtual File System (VFS)
- Talks to disk drivers

---

## 4️⃣ Device Drivers

- Disk drivers
- Network drivers
- Keyboard/mouse drivers
- GPU drivers

Drivers allow kernel to communicate with hardware.

---

## 5️⃣ Interrupt Handlers

- Timer interrupts
- Network interrupts
- Disk completion interrupts
- Exception handlers (divide by zero, page fault)

---

## 6️⃣ System Call Interface

This is how user programs request services.

Example:

```c
open("file.txt");
```
This enters kernel via syscall mechanism.
Kernel dispatches to the correct internal function.\

## 7️⃣ Networking Stack
- TCP/IP
- Sockets
- Packet routing
- Firewall hooks

All implemented inside kernel.


# How Kernel Starts
- Power on machine
- BIOS/UEFI loads bootloader
- Bootloader loads kernel into RAM
- Kernel initializes:
    - Memory
    - Devices
    - Scheduler
- Kernel starts first user process (like init or systemd)

After that, kernel always remains active.
