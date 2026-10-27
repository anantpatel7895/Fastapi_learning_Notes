# What Is an Interrupt?

An **interrupt** is a signal that temporarily pauses the CPU’s current execution so it can handle an important event.

> timer interrupt is the hardware feature, not operating system or software feature.

After handling the event, the CPU resumes the previous task.

In simple terms:
> The CPU has an **interrupt-request line** that is **sensed** by its **control unit** before each instruction execution.
> Something important happens → CPU pauses → handles it → continues execution.

---

# Why Do We Need Interrupts?

Without interrupts, the CPU would have to constantly check devices:

- “Is the keyboard pressed?”
- “Is the disk done?”
- “Has a network packet arrived?”
- “Has the timer expired?”

This constant checking is called **polling**.

Polling wastes CPU cycles.

Interrupts solve this by allowing devices to notify the CPU **only when necessary**.

---

# What Problems Do Interrupts Solve?

## 1️⃣ Wasting CPU Time (Polling Problem)

Without interrupts:
```java
while(true) {
check_keyboard();
}
```


The CPU keeps checking even if nothing happened.

With interrupts:

- Keyboard sends signal only when a key is pressed
- CPU handles it immediately
- No wasted cycles

✅ More efficient CPU usage

---

## 2️⃣ Multitasking Problem

How does the OS switch between threads?

Using **timer interrupts**.

Example:

- OS gives Thread T1 a 10ms time slice
- Timer interrupt fires
- OS switches to Thread T2

Without timer interrupts:

- One process could run forever
- No preemptive multitasking

✅ Enables fair CPU sharing

---

## 3️⃣ I/O Waiting Problem

I/O operations are slow (disk, network).

Without interrupts:

- CPU must wait until I/O finishes
- CPU remains idle

With interrupts:

- CPU starts disk read
- CPU executes other tasks
- Disk sends interrupt when finished

✅ CPU stays productive

---

## 4️⃣ Error Handling Problem

If a program does:

- Divide by zero
- Invalid memory access

The CPU raises an **exception interrupt**.

The OS handles it (e.g., segmentation fault).

✅ Protects system stability


