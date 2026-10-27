# Why Context Switching Is Expensive

## 🧠 What Is a Context Switch?

A context switch happens when the OS switches the CPU from:

Thread T1 → Thread T2

The OS must:

1. Save T1’s CPU registers  
2. Load T2’s CPU registers  
3. Possibly change memory mappings  
4. Resume execution  

This sounds small — but the real cost is deeper.

---

## 🚨 Why It Is Expensive

### 1️⃣ Pipeline Flush

Modern CPUs have deep pipelines (10–20+ stages).

When switching:

- The pipeline is flushed  
- Speculative work is discarded  
- CPU must refill the pipeline  

This wastes CPU cycles.

---

### 2️⃣ Cache Pollution (Biggest Cost)

Each thread has:

- Its own stack  
- Its own working data  
- Its own instruction flow  

When switching:

- L1 cache may contain T1’s data  
- T2 now needs different data  
- Cache misses occur  
- CPU must fetch from L2/L3/RAM  

RAM is ~100x slower than L1 cache.

This is the biggest performance penalty.

---

### 3️⃣ TLB Flush

CPU uses a **TLB (Translation Lookaside Buffer)** to cache virtual → physical address mappings.

When switching processes:

- Page tables may change  
- TLB entries may become invalid  
- TLB miss causes extra memory lookups  

This adds latency.

---

### 4️⃣ Branch Predictor Disruption

CPU predicts branches using history.

When switching threads:

- Prediction history becomes less accurate  
- More mispredictions occur  
- More pipeline flushes happen  

Performance drops.

---

### 5️⃣ OS Overhead

The OS must:

- Enter kernel mode  
- Save registers  
- Update scheduler structures  
- Restore registers  
- Return to user mode  

This alone costs thousands of CPU cycles.

---

## 📊 How Expensive Is It?

Typical cost:

- 1,000 – 10,000 CPU cycles  
- Sometimes more if cache impact is high  

At 3 GHz:

- 1,000 cycles ≈ 0.3 microseconds  
- 10,000 cycles ≈ 3 microseconds  

That seems small…

But if it happens 100,000 times per second, it becomes serious.

---

## 🔥 Why Developers Should Care

Too many context switches happen when:

- Too many threads  
- Lock contention  
- Blocking I/O  
- Over-threading CPU-bound tasks  
- Large thread pools  

Example mistake:

Spawning 200 threads on an 8-core CPU.

Result:

- Constant switching  
- Cache thrashing  
- Worse performance than using 8 threads  

---

## 🚀 When Context Switching Is Fine

For I/O-bound workloads:

- Thread blocks  
- OS switches to another  
- CPU remains productive  

This is good.

For CPU-bound workloads:

Too many switches = performance loss.

---

## 🏁 Final Practical Takeaway

Context switching is expensive mainly because it:

- Flushes the pipeline  
- Destroys cache locality  
- Disrupts branch prediction  
- Invalidates TLB entries  
- Requires kernel transitions  

Not because of saving registers.

---

## 🎯 Rule of Thumb

- CPU-bound → threads ≈ number of cores  
- I/O-bound → more threads is acceptable  
- High-performance systems → avoid unnecessary locking  