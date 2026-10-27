# Transformer Prefill vs Decode — Detailed Matrix & Shape Notes

## 1. Purpose

These notes explain Transformer inference in two stages:

1. **Prefill** — process the complete prompt and build the KV cache.
2. **Decode** — generate one new token at a time while reusing the KV cache.

Focus:
- Exact tensor shapes at every major step
- Matrix multiplication dimensions
- Q, K, V shapes
- Attention score shapes
- Attention output shapes
- FFN input/output shapes
- Residual connections
- KV-cache growth
- Why FFN is not cached
- Why previous tokens are not recomputed during decode

---

# 2. Example Configuration

Use this example throughout:

```text
Batch size (B)      = 1
Prompt tokens (T)   = 4
Hidden size (D)     = 4096
Attention heads (H) = 32
Head dimension (Dh) = 128
```

Because:

```text
D = H × Dh
4096 = 32 × 128
```

Example prompt:

```text
"The cat is sleeping"
```

Assume four tokens:

```text
t1 = The
t2 = cat
t3 = is
t4 = sleeping
```

During decoding, assume the next generated token is:

```text
t5 = peacefully
```

---

# 3. Decoder Transformer Layer

A simplified decoder Transformer layer:

```text
Input
  ↓
RMSNorm / LayerNorm
  ↓
Self-Attention
  ↓
Attention Output Projection
  ↓
Residual Add
  ↓
RMSNorm / LayerNorm
  ↓
FFN / MLP
  ↓
Residual Add
  ↓
Layer Output
```

Important:

> KV caching applies to the self-attention K/V states. It does not cache FFN activations.

---

# 4. Shape Notation

```text
B  = batch size
T  = sequence length
D  = hidden dimension
H  = number of attention heads
Dh = dimension per attention head
```

For this example:

```text
B  = 1
T  = 4
D  = 4096
H  = 32
Dh = 128
```

Common shapes:

```text
Hidden representation:
[B, T, D]

Q/K/V after splitting heads:
[B, H, T, Dh]

Attention scores:
[B, H, T, T]

Attention output before merging heads:
[B, H, T, Dh]

Attention output after merging heads:
[B, T, D]
```

---

# 5. PREFILL PHASE

## 5.1 What is Prefill?

Prefill processes the **entire prompt at once**.

For:

```text
"The cat is sleeping"
```

the model processes:

```text
t1 t2 t3 t4
```

together.

The hidden representation is:

```text
X = [1, 4, 4096]
```

Interpretation:

```text
Batch = 1
Tokens = 4
Features per token = 4096
```

Conceptually:

```text
X =
[
  x1  ← token 1, shape [4096]
  x2  ← token 2, shape [4096]
  x3  ← token 3, shape [4096]
  x4  ← token 4, shape [4096]
]
```

Combined tensor:

```text
[1, 4, 4096]
```

---

# 6. Prefill Step 1 — Token Embeddings

Token IDs:

```text
[token_1, token_2, token_3, token_4]
```

Shape:

```text
[1, 4]
```

Embedding lookup:

```text
Token IDs
[1, 4]
   ↓
Embedding
   ↓
[1, 4, 4096]
```

Therefore:

```text
X = [1, 4, 4096]
```

---

# 7. Prefill Step 2 — Normalization

```text
X_norm = RMSNorm(X)
```

Input:

```text
[1, 4, 4096]
```

Output:

```text
[1, 4, 4096]
```

Normalization does not change the shape.

```text
[1, 4, 4096]
      ↓
   RMSNorm
      ↓
[1, 4, 4096]
```

---

# 8. Prefill Step 3 — Q, K, V Projections

Mathematically:

```text
Q = X_norm W_Q
K = X_norm W_K
V = X_norm W_V
```

Assume:

```text
X_norm = [1, 4, 4096]

W_Q = [4096, 4096]
W_K = [4096, 4096]
W_V = [4096, 4096]
```

For Q:

```text
[1, 4, 4096]
      ×
[4096, 4096]
      ↓
[1, 4, 4096]
```

Therefore:

```text
Q = [1, 4, 4096]
K = [1, 4, 4096]
V = [1, 4, 4096]
```

---

# 9. Prefill Step 4 — Split Into Attention Heads

Before splitting:

```text
Q = [1, 4, 4096]
K = [1, 4, 4096]
V = [1, 4, 4096]
```

Since:

```text
4096 = 32 × 128
```

reshape into:

```text
Q = [1, 32, 4, 128]
K = [1, 32, 4, 128]
V = [1, 32, 4, 128]
```

Format:

```text
[Batch, Heads, Tokens, Head Dimension]
```

---

# 10. Prefill Step 5 — Build the KV Cache

During prefill, K and V are computed for every prompt token.

```text
K_cache = [1, 32, 4, 128]
V_cache = [1, 32, 4, 128]
```

Conceptually:

```text
K_cache:
K1 K2 K3 K4

V_cache:
V1 V2 V3 V4
```

The cache is later reused during decoding.

---

# 11. Prefill Step 6 — Attention Scores

Attention:

```text
Attention(Q,K,V)
=
softmax(QKᵀ / √Dh)V
```

Q:

```text
[1, 32, 4, 128]
```

K transpose:

```text
[1, 32, 128, 4]
```

Matrix multiplication:

```text
[1, 32, 4, 128]
               ×
[1, 32, 128, 4]
               ↓
[1, 32, 4, 4]
```

Therefore:

```text
Attention Scores = [1, 32, 4, 4]
```

The final two dimensions mean:

```text
4 query tokens × 4 key tokens
```

---

# 12. Prefill Causal Attention Matrix

For one head:

```text
             Keys
             t1  t2  t3  t4
Queries

t1           ✓   -   -   -
t2           ✓   ✓   -   -
t3           ✓   ✓   ✓   -
t4           ✓   ✓   ✓   ✓
```

Conceptually:

```text
[
 [s11,   -∞,   -∞,   -∞],
 [s21,  s22,   -∞,   -∞],
 [s31,  s32,  s33,   -∞],
 [s41,  s42,  s43,  s44]
]
```

Shape:

```text
[4, 4]
```

With batch and heads:

```text
[1, 32, 4, 4]
```

---

# 13. Prefill Step 7 — Softmax

Input:

```text
[1, 32, 4, 4]
```

Output:

```text
[1, 32, 4, 4]
```

Softmax changes values, not shape.

---

# 14. Prefill Step 8 — Attention Weights × V

Attention weights:

```text
[1, 32, 4, 4]
```

V:

```text
[1, 32, 4, 128]
```

Multiply:

```text
[1, 32, 4, 4]
               ×
[1, 32, 4, 128]
               ↓
[1, 32, 4, 128]
```

Therefore:

```text
Attention output before merging heads:

[1, 32, 4, 128]
```

---

# 15. Prefill Step 9 — Merge Heads

Current:

```text
[1, 32, 4, 128]
```

Since:

```text
32 × 128 = 4096
```

merge the heads:

```text
[1, 32, 4, 128]
        ↓
[1, 4, 4096]
```

Therefore:

> **Prefill attention output = `[1, 4, 4096]`**

There is one 4096-dimensional output vector for each of the four prompt tokens.

---

# 16. Prefill Step 10 — Attention Output Projection

```text
AttentionOutput × W_O
```

Shapes:

```text
[1, 4, 4096]
       ×
[4096, 4096]
       ↓
[1, 4, 4096]
```

Output:

```text
[1, 4, 4096]
```

---

# 17. Prefill Step 11 — First Residual Connection

Original input:

```text
X = [1, 4, 4096]
```

Attention branch:

```text
Attn = [1, 4, 4096]
```

Residual:

```text
[1, 4, 4096]
+
[1, 4, 4096]
----------------
[1, 4, 4096]
```

Output:

```text
X_attn = [1, 4, 4096]
```

---

# 18. Prefill Step 12 — Second Normalization

```text
X_ffn_input = RMSNorm(X_attn)
```

Input:

```text
[1, 4, 4096]
```

Output:

```text
[1, 4, 4096]
```

---

# 19. Prefill Step 13 — FFN / MLP

A simplified FFN:

```text
FFN(X) = W2 σ(W1 X)
```

Modern LLMs commonly use variants such as SwiGLU.

Assume an illustrative intermediate dimension:

```text
D_ff = 11008
```

First projection:

```text
[1, 4, 4096]
       ×
[4096, 11008]
       ↓
[1, 4, 11008]
```

Activation:

```text
[1, 4, 11008]
       ↓
activation
       ↓
[1, 4, 11008]
```

Second projection:

```text
[1, 4, 11008]
       ×
[11008, 4096]
       ↓
[1, 4, 4096]
```

Therefore:

```text
FFN input:
[1, 4, 4096]

FFN intermediate:
[1, 4, 11008]

FFN output:
[1, 4, 4096]
```

---

# 20. Important FFN Observation

FFN does not mix tokens with one another.

Conceptually:

```text
Token 1 [4096] → FFN → [4096]
Token 2 [4096] → FFN → [4096]
Token 3 [4096] → FFN → [4096]
Token 4 [4096] → FFN → [4096]
```

The GPU processes them together:

```text
[1, 4, 4096]
      ↓
     FFN
      ↓
[1, 4, 4096]
```

Attention mixes information between tokens.

FFN transforms each token representation independently.

---

# 21. Prefill Step 14 — Second Residual

```text
[1, 4, 4096]
+
[1, 4, 4096]
----------------
[1, 4, 4096]
```

Final output of this Transformer layer:

```text
[1, 4, 4096]
```

---

# 22. Complete Prefill Pipeline

```text
TOKEN IDs
[1, 4]
   ↓
Embedding
[1, 4, 4096]
   ↓
RMSNorm
[1, 4, 4096]
   ↓
Q/K/V projections
[1, 4, 4096]
   ↓
Split heads
[1, 32, 4, 128]
   ↓
Q × Kᵀ
[1, 32, 4, 4]
   ↓
Softmax
[1, 32, 4, 4]
   ↓
Softmax × V
[1, 32, 4, 128]
   ↓
Merge heads
[1, 4, 4096]
   ↓
Output projection
[1, 4, 4096]
   ↓
Residual Add
[1, 4, 4096]
   ↓
RMSNorm
[1, 4, 4096]
   ↓
FFN
[1, 4, 4096]
   ↓
Residual Add
[1, 4, 4096]
```

KV cache after prefill:

```text
K_cache = [1, 32, 4, 128]
V_cache = [1, 32, 4, 128]
```

---

# 23. DECODE PHASE

Prefill is complete.

Current cache:

```text
K_cache = [1, 32, 4, 128]
V_cache = [1, 32, 4, 128]
```

Now the model generates token 5.

Critical idea:

> Only token 5 enters the Transformer layer during this decode step.

Therefore:

```text
X_new = [1, 1, 4096]
```

NOT:

```text
[1, 5, 4096]
```

for the current new-token computation.

---

# 24. Decode Step 1 — New Token Input

New token:

```text
t5 = peacefully
```

Embedding:

```text
[1, 1, 4096]
```

Interpretation:

```text
Batch = 1
Sequence length being actively processed = 1
Hidden size = 4096
```

---

# 25. Decode Step 2 — RMSNorm

```text
[1, 1, 4096]
      ↓
   RMSNorm
      ↓
[1, 1, 4096]
```

---

# 26. Decode Step 3 — Compute Q, K, V for New Token

Only the new token needs new Q/K/V.

Before splitting:

```text
Q_new = [1, 1, 4096]
K_new = [1, 1, 4096]
V_new = [1, 1, 4096]
```

After splitting heads:

```text
Q_new = [1, 32, 1, 128]
K_new = [1, 32, 1, 128]
V_new = [1, 32, 1, 128]
```

---

# 27. Decode Step 4 — Update KV Cache

Before token 5:

```text
K_cache = [1, 32, 4, 128]
V_cache = [1, 32, 4, 128]
```

New K/V:

```text
K_new = [1, 32, 1, 128]
V_new = [1, 32, 1, 128]
```

Append along the sequence dimension:

```text
K_cache:
[1, 32, 4, 128]
        +
[1, 32, 1, 128]
        ↓
[1, 32, 5, 128]
```

Similarly:

```text
V_cache:
[1, 32, 4, 128]
        +
[1, 32, 1, 128]
        ↓
[1, 32, 5, 128]
```

Now:

```text
K_cache = [1, 32, 5, 128]
V_cache = [1, 32, 5, 128]
```

---

# 28. Decode Step 5 — Attention Scores

New query:

```text
Q_new = [1, 32, 1, 128]
```

Cached keys:

```text
K_cache = [1, 32, 5, 128]
```

Transpose:

```text
K_cacheᵀ = [1, 32, 128, 5]
```

Multiply:

```text
[1, 32, 1, 128]
               ×
[1, 32, 128, 5]
               ↓
[1, 32, 1, 5]
```

Therefore:

```text
Attention scores = [1, 32, 1, 5]
```

Interpretation:

```text
1 query token × 5 key tokens
```

---

# 29. Decode Attention Matrix

For one head:

```text
                Keys
             t1  t2  t3  t4  t5

Query t5     ✓   ✓   ✓   ✓   ✓
```

Matrix:

```text
[s51 s52 s53 s54 s55]
```

Shape for one head:

```text
[1, 5]
```

With batch and heads:

```text
[1, 32, 1, 5]
```

Compare:

```text
Prefill: [1, 32, 4, 4]
Decode:  [1, 32, 1, 5]
```

---

# 30. Decode Step 6 — Softmax

Input:

```text
[1, 32, 1, 5]
```

Output:

```text
[1, 32, 1, 5]
```

Only values change.

---

# 31. Decode Step 7 — Attention Weights × Cached V

Attention weights:

```text
[1, 32, 1, 5]
```

Cached V:

```text
[1, 32, 5, 128]
```

Multiply:

```text
[1, 32, 1, 5]
               ×
[1, 32, 5, 128]
               ↓
[1, 32, 1, 128]
```

Therefore:

```text
Attention output before merging heads:

[1, 32, 1, 128]
```

---

# 32. Decode Step 8 — Merge Heads

```text
[1, 32, 1, 128]
        ↓
32 × 128 = 4096
        ↓
[1, 1, 4096]
```

Therefore:

> **Decode attention output = `[1, 1, 4096]`**

Only the newly generated token gets a new attention output.

---

# 33. Decode Step 9 — Attention Output Projection

```text
[1, 1, 4096]
       ×
[4096, 4096]
       ↓
[1, 1, 4096]
```

---

# 34. Decode Step 10 — First Residual

```text
New token residual:
[1, 1, 4096]

Attention branch:
[1, 1, 4096]
```

Addition:

```text
[1, 1, 4096]
+
[1, 1, 4096]
----------------
[1, 1, 4096]
```

---

# 35. Decode Step 11 — Second RMSNorm

```text
[1, 1, 4096]
      ↓
   RMSNorm
      ↓
[1, 1, 4096]
```

---

# 36. Decode Step 12 — FFN

FFN input:

```text
[1, 1, 4096]
```

First projection:

```text
[1, 1, 4096]
       ×
[4096, 11008]
       ↓
[1, 1, 11008]
```

Activation:

```text
[1, 1, 11008]
       ↓
activation
       ↓
[1, 1, 11008]
```

Second projection:

```text
[1, 1, 11008]
       ×
[11008, 4096]
       ↓
[1, 1, 4096]
```

Therefore:

```text
FFN input:
[1, 1, 4096]

FFN intermediate:
[1, 1, 11008]

FFN output:
[1, 1, 4096]
```

---

# 37. Why Does FFN Receive Only One Token?

During prefill:

```text
t1 → FFN
t2 → FFN
t3 → FFN
t4 → FFN
```

All four were already processed.

During decode:

```text
t5 → FFN
```

There is no need to run:

```text
t1 → FFN
t2 → FFN
t3 → FFN
t4 → FFN
```

again.

Therefore:

```text
KV cache:
YES

FFN cache:
NO

Previous FFN computation repeated:
NO
```

This distinction is extremely important.

---

# 38. Decode Step 13 — Final Residual

```text
[1, 1, 4096]
+
[1, 1, 4096]
----------------
[1, 1, 4096]
```

Final output of this Transformer layer:

```text
[1, 1, 4096]
```

---

# 39. Complete Decode Pipeline

```text
NEW TOKEN
   ↓
Embedding
[1, 1, 4096]
   ↓
RMSNorm
[1, 1, 4096]
   ↓
Q/K/V
[1, 1, 4096]
   ↓
Split heads
[1, 32, 1, 128]
   ↓
Q_new × K_cacheᵀ
[1, 32, 1, 5]
   ↓
Softmax
[1, 32, 1, 5]
   ↓
Softmax × V_cache
[1, 32, 1, 128]
   ↓
Merge heads
[1, 1, 4096]
   ↓
Output projection
[1, 1, 4096]
   ↓
Residual Add
[1, 1, 4096]
   ↓
RMSNorm
[1, 1, 4096]
   ↓
FFN
[1, 1, 4096]
   ↓
Residual Add
[1, 1, 4096]
```

---

# 40. Prefill vs Decode — Complete Shape Table

| Stage | Prefill | Decode |
|---|---|---|
| Token IDs | `[1,4]` | `[1,1]` |
| Embedding | `[1,4,4096]` | `[1,1,4096]` |
| RMSNorm | `[1,4,4096]` | `[1,1,4096]` |
| Q before heads | `[1,4,4096]` | `[1,1,4096]` |
| K before heads | `[1,4,4096]` | `[1,1,4096]` |
| V before heads | `[1,4,4096]` | `[1,1,4096]` |
| Q after heads | `[1,32,4,128]` | `[1,32,1,128]` |
| K new | `[1,32,4,128]` | `[1,32,1,128]` |
| V new | `[1,32,4,128]` | `[1,32,1,128]` |
| K cache | `[1,32,4,128]` | `[1,32,5,128]` |
| V cache | `[1,32,4,128]` | `[1,32,5,128]` |
| Attention scores | `[1,32,4,4]` | `[1,32,1,5]` |
| Attention weights | `[1,32,4,4]` | `[1,32,1,5]` |
| Attention output/head | `[1,32,4,128]` | `[1,32,1,128]` |
| Attention output merged | `[1,4,4096]` | `[1,1,4096]` |
| Output projection | `[1,4,4096]` | `[1,1,4096]` |
| Residual after attention | `[1,4,4096]` | `[1,1,4096]` |
| FFN input | `[1,4,4096]` | `[1,1,4096]` |
| FFN intermediate | `[1,4,11008]` | `[1,1,11008]` |
| FFN output | `[1,4,4096]` | `[1,1,4096]` |
| Final layer output | `[1,4,4096]` | `[1,1,4096]` |

---

# 41. Most Important Matrix Multiplications — Prefill

## Q/K/V projection

```text
[1,4,4096]
×
[4096,4096]
=
[1,4,4096]
```

## Attention scores

```text
[1,32,4,128]
×
[1,32,128,4]
=
[1,32,4,4]
```

## Attention × V

```text
[1,32,4,4]
×
[1,32,4,128]
=
[1,32,4,128]
```

## Merge heads

```text
[1,32,4,128]
→
[1,4,4096]
```

## FFN up projection

```text
[1,4,4096]
×
[4096,11008]
=
[1,4,11008]
```

## FFN down projection

```text
[1,4,11008]
×
[11008,4096]
=
[1,4,4096]
```

---

# 42. Most Important Matrix Multiplications — Decode

## Q/K/V projection

```text
[1,1,4096]
×
[4096,4096]
=
[1,1,4096]
```

## Attention scores

```text
[1,32,1,128]
×
[1,32,128,5]
=
[1,32,1,5]
```

## Attention × cached V

```text
[1,32,1,5]
×
[1,32,5,128]
=
[1,32,1,128]
```

## Merge heads

```text
[1,32,1,128]
→
[1,1,4096]
```

## FFN up projection

```text
[1,1,4096]
×
[4096,11008]
=
[1,1,11008]
```

## FFN down projection

```text
[1,1,11008]
×
[11008,4096]
=
[1,1,4096]
```

---

# 43. KV Cache Growth

Suppose the prompt has four tokens.

After prefill:

```text
K = [1,32,4,128]
V = [1,32,4,128]
```

After generating token 5:

```text
K = [1,32,5,128]
V = [1,32,5,128]
```

After token 6:

```text
K = [1,32,6,128]
V = [1,32,6,128]
```

After token 7:

```text
K = [1,32,7,128]
V = [1,32,7,128]
```

After token 8:

```text
K = [1,32,8,128]
V = [1,32,8,128]
```

Therefore:

```text
Cache length:
4 → 5 → 6 → 7 → 8 → ...
```

But the current decode query remains:

```text
Q = [1,32,1,128]
```

So:

> One new query attends to an increasingly long KV cache.

---

# 44. Why KV Cache Saves Computation

Without KV cache, at every generation step the model would repeatedly calculate K and V for old tokens.

At token 6, without caching:

```text
K1 K2 K3 K4 K5 K6
V1 V2 V3 V4 V5 V6
```

With KV cache:

```text
Already stored:
K1 K2 K3 K4 K5
V1 V2 V3 V4 V5

Only compute:
K6
V6
```

Then append:

```text
K1 K2 K3 K4 K5 K6
V1 V2 V3 V4 V5 V6
```

---

# 45. Why FFN Does Not Need a Cache

FFN is applied independently to each token.

During prefill:

```text
t1 → FFN
t2 → FFN
t3 → FFN
t4 → FFN
```

These computations are already complete.

During decode:

```text
t5 → FFN
```

No previous FFN computation needs to be repeated.

Therefore:

```text
KV cache:
YES

FFN cache:
NO

Old FFN computations:
NOT repeated
```

---

# 46. Core Mental Model

```text
                 Transformer Layer
                       │
             ┌─────────┴─────────┐
             │                   │
          Attention             FFN
             │                   │
       mixes tokens        processes each token
             │                   │
        KV cache            no KV cache
```

Attention during decode:

```text
New Q
 │
 ├───────────────┐
 │               │
 ▼               ▼
Q_new         K/V Cache
 │               │
 └───────┬───────┘
         ↓
    Attention
         ↓
   [1,1,4096]
```

FFN during decode:

```text
[1,1,4096]
      ↓
     FFN
      ↓
[1,1,4096]
```

---

# 47. Prefill vs Decode — Visual Summary

## Prefill

```text
Prompt:
t1  t2  t3  t4
│   │   │   │
└───┴───┴───┘
      ↓
[1,4,4096]
      ↓
Attention
      │
      ├── Q: [1,32,4,128]
      ├── K: [1,32,4,128]
      └── V: [1,32,4,128]
      ↓
Scores:
[1,32,4,4]
      ↓
Attention output:
[1,4,4096]
      ↓
FFN
      ↓
[1,4,4096]

KV Cache:
K = [1,32,4,128]
V = [1,32,4,128]
```

## Decode

```text
Previous:
t1  t2  t3  t4
│   │   │   │
└───┴───┴───┴───► KV Cache

New:
t5
│
▼
[1,1,4096]
│
▼
Attention
│
├── Q_new: [1,32,1,128]
├── K_new: [1,32,1,128]
└── V_new: [1,32,1,128]
│
▼
Updated cache:
K = [1,32,5,128]
V = [1,32,5,128]
│
▼
Scores:
[1,32,1,5]
│
▼
Attention output:
[1,1,4096]
│
▼
FFN
│
▼
[1,1,4096]
```

---

# 48. One Sentence to Remember

> **Prefill processes all prompt tokens together, producing `[B,T,D]` representations and building the KV cache; decode processes only one new token, producing `[B,1,D]`, while that token's query attends to the growing cached K/V sequence.**

---

# 49. Interview Cheat Sheet

### Q: Attention output shape during prefill?

```text
[B,T,D]
```

Example:

```text
[1,4,4096]
```

### Q: Attention output shape during decode?

```text
[B,1,D]
```

Example:

```text
[1,1,4096]
```

### Q: Attention score shape during prefill?

```text
[B,H,T,T]
```

Example:

```text
[1,32,4,4]
```

### Q: Attention score shape during decode?

```text
[B,H,1,T]
```

If the cache currently contains 5 tokens:

```text
[1,32,1,5]
```

### Q: What grows during decoding?

The KV-cache sequence dimension:

```text
[B,H,T,Dh]
```

becomes:

```text
[B,H,T+1,Dh]
```

### Q: Does FFN use KV cache?

```text
No.
```

### Q: Does FFN recompute previous tokens during decode?

```text
No.
```

Only the new token passes through the FFN.

### Q: Why is decode input `[B,1,D]`?

Because only one newly generated token is actively processed at each autoregressive decode step.

---

# 50. Final Shape Flow

## Prefill

```text
Token IDs
[1,4]
   ↓
Embedding
[1,4,4096]
   ↓
Q/K/V
[1,4,4096]
   ↓
Heads
[1,32,4,128]
   ↓
QKᵀ
[1,32,4,4]
   ↓
Softmax × V
[1,32,4,128]
   ↓
Merge Heads
[1,4,4096]
   ↓
FFN
[1,4,4096]
   ↓
Layer Output
[1,4,4096]
```

## Decode

```text
New Token
[1,1]
   ↓
Embedding
[1,1,4096]
   ↓
Q/K/V
[1,1,4096]
   ↓
Heads
[1,32,1,128]
   ↓
QK_cacheᵀ
[1,32,1,5]
   ↓
Softmax × V_cache
[1,32,1,128]
   ↓
Merge Heads
[1,1,4096]
   ↓
FFN
[1,1,4096]
   ↓
Layer Output
[1,1,4096]
```

---

# 51. Final Mental Model

```text
                 PREFILL
                    │
          Process entire prompt
                    │
                    ▼
                 [B,T,D]
                    │
          ┌─────────┴─────────┐
          │                   │
      Attention              FFN
          │                   │
      Q/K/V all T         all T tokens
          │                   │
          ▼                   ▼
    Build KV Cache        [B,T,D]
          │
          ▼
       DECODE
          │
     one new token
          │
          ▼
        [B,1,D]
          │
      Attention
          │
      Q_new + KV Cache
          │
          ▼
       [B,1,D]
          │
          ▼
         FFN
          │
          ▼
       [B,1,D]
```

## Central idea

```text
PREFILL:
[B,T,D] → process T tokens → build KV cache

DECODE:
[B,1,D] → one new token → attend to cached K/V → FFN → [B,1,D]
```

This is the fundamental shape-level understanding of Transformer inference with KV caching.
