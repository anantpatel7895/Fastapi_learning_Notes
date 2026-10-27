# Process Control Block (PCB)

## 1. Introduction

A **Process Control Block (PCB)** is a data structure maintained by the operating system to store all the information required to manage a process.

Each process in the system has its own PCB.

The PCB allows the operating system to:
- Track process execution
- Perform context switching
- Manage scheduling
- Control resource allocation

---

## 2. Definition

A Process Control Block (PCB) is a kernel-level data structure that contains complete information about a process.

It is created when a process is created and deleted when the process terminates.

---

## 3. Location of PCB

PCBs are stored in:

- **Kernel Space**
- Inside a structure commonly called the **Process Table**

User programs cannot directly access PCBs.

---

## 4. Components of PCB

A PCB typically contains the following fields:

### 4.1 Process Identification Information
- Process ID (PID)
- Parent Process ID (PPID)
- User ID (UID)

### 4.2 Process State
Indicates the current state of the process:
- New
- Ready
- Running
- Waiting / Blocked
- Terminated

### 4.3 Program Counter
- Address of the next instruction to be executed.

### 4.4 CPU Registers
- General-purpose registers
- Stack pointer
- Base pointer
- Status register

These are saved during context switching.

### 4.5 CPU Scheduling Information
- Priority
- Scheduling queue pointers
- Time slice information

### 4.6 Memory Management Information
- Base and bound(limit) registers
- Page tables
- Segment tables
- Memory allocation details

### 4.7 I/O Status Information
- List of open files
- Allocated devices
- I/O request status

### 4.8 Accounting Information
- CPU time used
- Execution time
- Process creation time
- Resource usage

---

## 5. Role of PCB in Context Switching

During a context switch:

1. The operating system saves the current process state into its PCB.
2. The OS selects another process.
3. The OS loads the saved state of the new process from its PCB.
4. Execution resumes from the saved program counter.

Without PCB, multitasking would not be possible.

---

## 6. Lifecycle of PCB

### Process Creation
- OS creates a PCB.
- Assigns PID.
- Initializes required fields.

### Process Execution
- PCB is updated continuously.

### Process Termination
- PCB is removed from the **process table**.
- Resources are released.

---

## 7. PCB vs Process

A process is a program in execution.

A PCB is the data structure that stores information about that process.

> One Process = One PCB

---

## 8. Simple Diagram
```css
+----------------------------+
| Process ID (PID) |
+----------------------------+
| Process State |
+----------------------------+
| Program Counter |
+----------------------------+
| CPU Registers |
+----------------------------+
| Scheduling Information |
+----------------------------+
| Memory Management Info |
+----------------------------+
| I/O Status Information |
+----------------------------+
| Accounting Information |
+----------------------------+
```


---

## 9. Key Points Summary

- PCB is stored in **kernel space**.
- Each process has its own PCB.
- PCB is essential for context switching.
- PCB is managed only by the operating system.
- PCB is created at process creation and destroyed at termination.

---

## 10. Conclusion

The Process Control Block is a fundamental concept in operating systems. It enables process management, scheduling, protection, and multitasking. Without PCB, modern operating systems would not be able to support multiple processes efficiently.
