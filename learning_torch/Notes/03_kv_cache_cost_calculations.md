# 🧮 KV Caching — The Cost Calculations (Worked Out)

Companion note for `07_kv_caching_from_scratch.ipynb`.

Every number below is worked out step by step, using **Llama-3-8B** as the concrete model.

---

# 📦 Model Numbers Used Throughout

| symbol | meaning | value |
|---|---|---|
| `d_model` | hidden size | 4096 |
| `vocab_size` | number of tokens in vocabulary | 128,256 |
| `n_layers` | transformer blocks | 32 |
| `n_heads` | query heads | 32 |
| `n_kv_heads` | **key/value** heads (GQA) | 8 |
| `d_head` | dimension per head | 128 |
| `P` | prompt length (example) | 2048 |

> Note `n_kv_heads = 8`, not 32. Llama 3 uses **GQA**, where 4 query heads share one K/V head.
> Only `n_kv_heads` matters for cache size — this is the whole point of GQA.

---

# 1️⃣ Cost of `lm_head` — Per Position

`lm_head` is a single matrix:

```python
lm_head.weight.shape = (vocab_size, d_model) = (128256, 4096)
```

### Parameter count

```
128,256 × 4,096 = 525,336,576  ≈ 525 M parameters
```

> This one matrix is often the **largest single matrix in the model**.

### FLOPs to produce logits for ONE position

One position = one vector of size `d_model` multiplied by that matrix.
Each of the `vocab_size` outputs needs `d_model` multiplies + `d_model` adds:

```
FLOPs = 2 × d_model × vocab_size
      = 2 × 4,096 × 128,256
      = 1,050,673,152
      ≈ 1.05 GFLOP per position
```

---

# 2️⃣ Prefill: All Positions vs Last Position Only

Prefilling a prompt of `P = 2048` tokens.

### ❌ Naive — run `lm_head` on all 2048 positions

```
2,048 × 1,050,673,152 = 2,151,778,615,296
                      ≈ 2.15 TFLOP
```

### ✅ Optimised — slice to the last position first, then run `lm_head`

```
    1 × 1,050,673,152 = 1,050,673,152
                      ≈ 1.05 GFLOP
```

### Saving

```
2.15 TFLOP / 1.05 GFLOP = 2,048×
```

**Same matmul, 2048× less of it.**

### Why it is safe to skip the others

During **generation**, rows `0 … P-2` predict tokens that are *already in the prompt*.
Only row `P-1` predicts something unknown. (During **training** this is NOT true —
teacher forcing uses all `P` rows as `P` training signals.)

```python
# ❌ wasteful                          # ✅ cheap
logits = lm_head(H)                    logits = lm_head(H[:, -1:, :])
logits = logits[:, -1, :]              # (B, 1, vocab)
```

> The order matters: **slice, then project.** Not project, then slice.

---

# 3️⃣ The Logits Memory Blow-Up ⚠️

More dangerous than the FLOPs. Logits are usually kept in **fp32 (4 bytes)** even in a bf16
model, because softmax / cross-entropy need the precision.

### ❌ All positions

```
elements = P × vocab_size = 2,048 × 128,256 = 262,668,288
bytes    = 262,668,288 × 4 = 1,050,673,152 bytes
         ≈ 1.05 GB   (0.98 GiB)
```

### ✅ Last position only

```
elements = 1 × 128,256 = 128,256
bytes    = 128,256 × 4 = 513,024 bytes
         ≈ 0.49 MiB
```

### Saving

```
1.05 GB  →  0.5 MB      (2,048× smaller)
```

> **~1 GB for a tensor you throw away.** This is a well-known cause of OOM crashes on
> long-prompt prefill. HuggingFace exposes `num_logits_to_keep` (renamed `logits_to_keep` in
> newer versions) precisely to avoid it — set it to `1`.

---

# 4️⃣ KV Cache Size

The formula:

```
cache_bytes = 2 × batch × n_layers × n_kv_heads × seq_len × d_head × bytes_per_element
              ↑
        K and V (two tensors)
```

### Per token (batch = 1, fp16 → 2 bytes)

```
2 × 1 × 32 × 8 × 1 × 128 × 2
= 2 × 32 × 8 × 128 × 2
= 131,072 bytes
= 128 KiB per token
```

### Scaling with context length (batch = 1)

| context | calculation | cache size |
|---|---|---|
| 1,024 | 131,072 × 1,024 | **0.12 GiB** |
| 8,192 | 131,072 × 8,192 | **1.00 GiB** |
| 32,768 | 131,072 × 32,768 | **4.00 GiB** |
| 131,072 | 131,072 × 131,072 | **16.00 GiB** |

### Scaling with batch size (context = 8,192)

| batch | cache size |
|---|---|
| 1 | 1.00 GiB |
| 8 | 8.00 GiB |
| 32 | **32.00 GiB** |

> At batch 32 with 8k context the cache alone exceeds the **16 GB of model weights**.
> This is why KV cache size, not model size, is usually what limits serving throughput.

### 🔍 What if there were no GQA?

With `n_kv_heads = 32` (plain multi-head) instead of 8:

```
131,072 × (32 / 8) = 524,288 bytes = 512 KiB per token
8k context → 4.00 GiB instead of 1.00 GiB
```

**GQA cut the cache 4×.** That is its entire reason for existing.
MQA (`n_kv_heads = 1`) would cut it 32×.

---

# 5️⃣ Attention Work: O(T³) → O(T²)

Counting **entries of the attention score matrix** for prompt `P`, generating `N` tokens.

### ❌ Without cache

Step `i` feeds the whole sequence, producing a `(P+i) × (P+i)` matrix:

```
total = Σ (P+i)²   for i = 0 … N-1
```

### ✅ With cache

Prefill produces `P × P`. Each decode step produces only `1 × (P+i)` — **one row**:

```
total = P² + Σ (P+i)   for i = 0 … N-1
```

### Numbers

| prompt `P` | new `N` | no cache | cached | speedup |
|---:|---:|---:|---:|---:|
| 8 | 8 | 1,100 | 156 | 7.1× |
| 128 | 128 | 4,868,800 | 40,896 | 119.1× |
| 1,024 | 4,096 | 44,368,746,496 | 13,629,440 | **3,255×** |

The saving **grows with sequence length** — it is a change in complexity class, not a constant
factor.

### Plus the projections

Separately from attention: without a cache, every step re-projects the **whole sequence**
through `W_k` and `W_v`. With a cache, every step projects exactly **one** token.

```
At 4,096 tokens of context → 4,096× less K/V projection work.
```

---

# 📋 Summary Table

| quantity | without optimisation | with optimisation | factor |
|---|---|---|---|
| `lm_head` FLOPs (prefill 2048) | 2.15 TFLOP | 1.05 GFLOP | 2,048× |
| logits memory (prefill 2048) | 1.05 GB | 0.5 MB | 2,048× |
| attention score entries (1k+4k) | 44.4 B | 13.6 M | 3,255× |
| K/V projections per decode step | `T` tokens | 1 token | `T`× |
| KV cache, 8k ctx (MHA → GQA) | 4.00 GiB | 1.00 GiB | 4× |

---

# ⚖️ The Trade-Off in One Line

> KV caching converts **repeated computation** into **stored memory**.
> Compute drops from O(T³) to O(T²); memory grows linearly with `T` and never shrinks.

Everything else in modern inference — GQA, MQA, cache quantisation, sliding-window attention,
PagedAttention — exists to fight the **memory** side of that trade.
