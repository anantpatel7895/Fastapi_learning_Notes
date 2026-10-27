# CPU and OS: Interaction, Pipelining, and Context Switching

## 1. Overview: OS vs CPU Roles

| Component | Role |
|-----------|------|
| **CPU** | Executes instructions, handles arithmetic, memory access, branching, and interrupts. Contains pipelines, caches, registers, and ALU. |
| **OS**  | Manages resources, schedules processes, handles I/O, memory, and context switching. Provides abstraction so multiple processes can run "simultaneously." |

**Key point:** The CPU cannot multitask itself; it executes **one instruction at a time per core**. Multitasking is enabled by the OS using **time slices, interrupts, and context switches**.

---

## 2. CPU Instruction Pipeline

Modern CPUs use **pipelines** to execute instructions efficiently. A simplified pipeline includes:

1. **Fetch:** Get the instruction from memory (or L1 cache).  
2. **Decode:** Understand what the instruction does.  
3. **Execute:** Perform arithmetic/logic in ALU.  
4. **Memory Access:** Load/store data if needed.  
5. **Write Back:** Write result to a register.  

### Pipelining

Multiple instructions are in different stages simultaneously.

**Example:**

| Cycle | Stage |
|-------|-------|
| 1     | Instruction 1 fetch |
| 2     | Instruction 1 decode + Instruction 2 fetch |
| 3     | Instruction 1 execute + Instruction 2 decode + Instruction 3 fetch |

**Benefits:** Improves CPU throughput.  
**Hazards:**

- **Data hazard:** Instruction depends on result of previous instruction.  
- **Control hazard:** Branch prediction errors.  
- **Structural hazard:** Hardware resource conflict.

---

## 3. OS and CPU Interaction

### 3.1 Scheduler and Time Slicing

The CPU runs a single instruction stream per core, but the OS **preempts processes**.

- OS scheduler uses **timer interrupts** to enforce time slices.

**Example:**

1. CPU executes process **P1**.  
2. Timer interrupt fires after 10ms.  
3. CPU jumps to OS interrupt handler.  
4. OS saves P1 state, selects next process **P2**, loads P2 state.  
5. CPU resumes execution of P2.

### 3.2 Interrupt Handling

- I/O devices, network cards, or timers send **hardware interrupts**.
- CPU pipeline is interrupted:
  1. Current instruction completes (or pipeline flushed).  
  2. CPU jumps to interrupt vector (OS handler).  
  3. OS handles event (e.g., disk finished writing).  
  4. OS schedules ready processes and resumes one of them.

---

## 4. Context Switching: Step by Step

Context switching is **stopping one process and starting another**.

**Steps:**

1. Interrupt triggers (timer or I/O).  
2. CPU pipeline flushes partially executed instructions.  
3. OS saves **registers and program counter** of current process into its PCB (Process Control Block):
   - General-purpose registers (R0–R15)  
   - Stack pointer (SP)  
   - Program counter (PC)  
   - Status registers (flags)  
4. OS updates process state in PCB (**RUNNING → READY or WAITING**).  
5. Scheduler selects next process to run.  
6. OS loads next process PCB into CPU registers.  
7. CPU pipeline refills with instructions of new process (may cause pipeline stalls).  
8. Execution resumes on new process.

**CPU-level impact:**

- **Cache invalidation/misses:** New process may have data not in L1/L2 cache → slower execution initially.  
- **TLB flushes:** Virtual memory mapping may change.  
- **Pipeline flushes:** Pipeline must start over → wasted cycles.

---

## 5. OS and CPU Clock Coordination

- **CPU clock:** Drives instruction execution and pipeline timing, usually several GHz.  
- **OS clock:** Driven by **timer interrupts** (PIT or APIC), e.g., every 1–10 ms.  

**Each tick allows the OS to:**

- Update system time.  
- Check if a process time slice expired.  
- Preempt CPU if needed.

---

## 6. How Pipeline and Context Switching Interact

- Context switch causes **pipeline flush**:
  - Pipeline contains instructions from old process → cannot continue.  
  - CPU discards partially executed instructions.  
  - CPU refills pipeline with instructions of new process.  
  - CPU stalls while OS loads registers and memory mappings.  

**Optimization:** Efficient OS scheduling tries to pick **cache-friendly processes** to reduce pipeline stalls and cache misses.