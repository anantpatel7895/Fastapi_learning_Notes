

# Multi-Head Attention vs Single-Head Attention

# IMPORTANT NOTE:

However, the important thing to understand is that **multihead** is a **logical split only**. The Query, Key, and Value are **not physically split into separate matrices, one for each Attention head**. A single data matrix is used for the Query, Key, and Value, respectively, with logically separate sections of the matrix for each Attention head. Similarly, **there are not separate Linear layers, one for each Attention head**. All the Attention heads share the same Linear layer but simply operate on their ‘own’ logical section of the data matrix.

## ❓ Original Claim քննարկ

> “Multi-head is only a logical split. Query, Key, and Value are not physically separate per head. A single matrix is used, and heads operate on different sections. There are no separate linear layers; all heads share the same linear layer.”

### ⚠️ Verdict: **Partially correct but conceptually misleading**

---

## ✅ What is Actually True

In modern Transformer implementations:

- Query (Q), Key (K), and Value (V) projections are implemented using **one large matrix each**.
- These matrices are shaped to produce outputs for all heads at once.

### Example:

Instead of defining separate weights per head:

```python
# Conceptual (not how it's implemented efficiently)
Wq1, Wq2, ..., Wqh
```

We use a single matrix:

```python
W_Q = nn.Linear(d_model, h * d_k)  # Projects to all heads
```

Then reshape:

```python
(batch, seq_len, h * d_head) → (batch, seq_len, h, d_head)
``` 

> 👉 This makes computation efficient (parallelized, GPU-friendly).

# Multi-head attention

```python
Q = XWq  # produces all heads together
K = XWk
V = XWv

# reshape into multiple heads
Q → (h heads)
K → (h heads)
V → (h heads)

Apply attention per head:
head_i = Attention(Q_i, K_i, V_i)

Concatenate all heads:
Concat(head_1, ..., head_h)

Final linear projection
```

> Multi-head attention is many independent attention heads, efficiently implemented as one large matrix—not just a simple logical split.

