# In One Timer Interval, How Many Instructions Execute?

> during a single time slice on a single core, only the currently scheduled thread’s instructions execute.

# On One CPU Core

At any given moment:
> One core runs one thread (ignoring hyperthreading for now).

So during a 10ms timer slice:
- Only Thread T1 executes
- Millions of T1’s instructions run
- No instructions from T2 or T3 run on that core

It depends on three main factors:

- **CPU frequency (GHz)**
- **IPC (Instructions Per Cycle)**
- **Length of time slice** (e.g., 1ms, 10ms)

---

## Example Calculation

Assume:

- **CPU = 3 GHz** (3 billion cycles per second)
- **IPC ≈ 2 instructions per cycle**
- **Time slice = 10 ms**

---

## Step 1: Calculate Cycles in 10ms

CPU speed:

3,000,000,000 cycles/sec

Time slice:

10 ms = 0.01 sec

So cycles in 10ms:

3,000,000,000 × 0.01  
= **30,000,000 cycles**

---

## Step 2: Calculate Instructions Executed

If:

IPC = 2 instructions per cycle

Then:

30,000,000 × 2  
= **60,000,000 instructions**

---

## Final Result

In one 10ms time slice:

👉 Approximately **50–100 million instructions** may execute  
(depending on real IPC and workload)

---

## If Time Slice Is 1ms

1 ms = 0.001 sec

Cycles:

3,000,000,000 × 0.001  
= 3,000,000 cycles

Instructions:

3,000,000 × 2  
= **6,000,000 instructions**

---

## Key Takeaway

Even in a very small time slice:

- The CPU executes **millions of instructions**
- Not thousands

That’s why modern systems feel extremely fast.