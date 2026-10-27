# Understanding the Dimensions of Q, K, V in Self-Attention

## 1. Introduction

In transformer models, especially those based on the **Self-Attention Mechanism**, the input embeddings are transformed into three different representations:
- Query (Q)
- Key (K)
- Value (V)

A common misconception is that the dimensions of Q, K, and V must be the same as the input embedding dimension. This is **not always true**.

---

## 2. Input Embedding Dimension

Let:
- `d_model` = dimension of the input embedding vector

Example:
```python
d_model = 512  # This is the dimension of the input embedding vector
``` 
> Each token in a sequence is represented as a vector of size 512.

---

## 3. Learnable Projection Matrices

To compute Q, K, and V, we use three learnable weight matrices:

```
W_Q → shape: (d_model, d_k)
W_K → shape: (d_model, d_k)
W_V → shape: (d_model, d_v)
```

These matrices project the input embeddings into new vector spaces.

---

## 4. Computing Q, K, V

Given:
```python
Q = x @ W_Q     # shape: (seq_length, d_k)
K = x @ W_K     # shape: (seq_length, d_k)
V = x @ W_V     # shape: (seq_length, d_v)
```

Where:
- `x` = input Matrix(batch_size, seq_length, d_model) 
- `W_Q, W_K, W_V`  are the learnable projection matrices
- `d_k` = dimension of the query and key vectors OR the length of query and key vectors of each token in sequence.
- `d_v` = dimension of the value vectors

---

## 5. Key Insight

### ❗ Important:

The dimensions `d_k` and `d_v` are **not required** to be equal to `d_model`.

So:
```python   
d_k ≠ d_model (in general)
d_v ≠ d_model (in general)
```
BUT:
```python
the shape of W_Q, W_K must be (d_model, d_k)
the shape of W_V must be (d_model, d_v)
```

---

## 6. Multi-Head Attention Case

In practice, transformers use **multi-head attention**.

Let:
- `h` = number of attention heads

Then:
```python
d_k = d_model // h
d_v = d_model // h
```


### Example:
```python
d_model = 512
h = 8
d_k = d_model // h
d_v = d_model // h
```

Each head works with lower-dimensional projections.

---

## 7. Why Reduce Dimensions?

Reducing dimensions per head:
- Improves computational efficiency
- Allows multiple attention heads to learn different relationships
- Keeps total computation roughly constant

---

## 8. When Are Dimensions Equal?

Your original statement becomes correct **only in a special case**:

```python
d_k = d_v = d_model
```
This is a specific design choice, but it is **not a requirement** for the self-attention mechanism to function correctly.


This happens when:
- Single-head attention is used
- No dimensionality reduction is applied

---

## 9. Summary

| Component | Typical Shape |
|----------|--------------|
| Input X  | (seq_len, d_model) |
| W_Q      | (d_model, d_k) |
| W_K      | (d_model, d_k) |
| W_V      | (d_model, d_v) |
| Q        | (seq_len, d_k) |
| K        | (seq_len, d_k) |
| V        | (seq_len, d_v) |

---

## 10. Final Takeaway

> Q, K, and V are **linear projections** of the input embeddings, and their dimensions are **design choices**, not strict constraints tied to the input embedding size.

---