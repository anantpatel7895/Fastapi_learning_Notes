# Mixture of Experts (MoE): Complete Mathematical Walkthrough

## 5 input tokens × 3 dimensions × 7 experts

This is a fully worked, hand-calculable example of how a simplified MoE Transformer processes one input sequence.

> **Important:** Real Llama-family models use much larger dimensions, multiple attention heads, RMSNorm, RoPE, SwiGLU, residual connections, and implementation-specific MoE routing. This document uses tiny matrices so every important operation can be followed mathematically.

---

# 1. Overall architecture

We will trace:

```text
5 input tokens
      │
      ▼
Embedding matrix
5 × 3
      │
      ▼
Q, K, V
      │
      ▼
Self-Attention
      │
      ├── QKᵀ
      ├── Scale
      ├── Causal Mask
      ├── Softmax
      └── × V
      │
      ▼
Attention output
5 × 3
      │
      ▼
MoE Router
      │
      ▼
5 × 7 router scores
      │
      ▼
Softmax
      │
      ▼
Top-2 expert selection
      │
      ├──────────┬──────────┐
      ▼          ▼          ▼
   Expert 1   Expert 2   ... Expert 7
      │          │
      └────┬─────┘
           ▼
   Weighted combination
           │
           ▼
      MoE output
         5 × 3
           │
           ▼
   Residual connection
           │
           ▼
      Layer output
```

---

# 2. Our example

We have:

- 5 tokens
- Embedding dimension = 3
- 7 experts
- Top-K = 2

Tokens:

```text
T1 = I
T2 = am
T3 = Java
T4 = developer
T5 = today
```

We will use:

$$
X =
\begin{bmatrix}
1&0&1\\
0&1&1\\
1&2&0\\
2&1&1\\
0&1&2
\end{bmatrix}
$$

Therefore:

$$
\boxed{X\in R^{5\times3}}
$$

Rows are tokens.

Columns are hidden dimensions.

---

# 3. Embeddings

The five token vectors are:

$$
T_1=[1,0,1]
$$

$$
T_2=[0,1,1]
$$

$$
T_3=[1,2,0]
$$

$$
T_4=[2,1,1]
$$

$$
T_5=[0,1,2]
$$

Matrix:

```text
             dim1  dim2  dim3
T1 = I        1     0     1
T2 = am       0     1     1
T3 = Java     1     2     0
T4 = developer2    1     1
T5 = today    0     1     2
```

---

# 4. Self-attention

The simplified attention equations are:

$$
Q=XW_Q
$$

$$
K=XW_K
$$

$$
V=XW_V
$$

We choose:

$$
W_Q=W_K=I
$$

where:

$$
I=
\begin{bmatrix}
1&0&0\\
0&1&0\\
0&0&1
\end{bmatrix}
$$

Therefore:

$$
Q=K=X
$$

---

## 4.1 V projection

Choose:

$$
W_V=
\begin{bmatrix}
0.5&0&0\\
0&0.5&0\\
0&0&0.5
\end{bmatrix}
$$

Therefore:

$$
V=XW_V
$$

and:

$$
V=
\begin{bmatrix}
0.5&0&0.5\\
0&0.5&0.5\\
0.5&1&0\\
1&0.5&0.5\\
0&0.5&1
\end{bmatrix}
$$

Dimensions:

$$
X:5\times3
$$

$$
W_V:3\times3
$$

$$
V:5\times3
$$

---

# 5. Calculate QKᵀ

Attention score equation:

$$
S=\frac{QK^T}{\sqrt{d_k}}
$$

Here:

$$
d_k=3
$$

so:

$$
\sqrt{3}\approx1.732
$$

Since:

$$
Q=K=X
$$

we first calculate:

$$
QK^T=XX^T
$$

---

## 5.1 Row 1

$$
T_1=[1,0,1]
$$

Dot products:

### With T1

$$
1(1)+0(0)+1(1)=2
$$

### With T2

$$
1(0)+0(1)+1(1)=1
$$

### With T3

$$
1(1)+0(2)+1(0)=1
$$

### With T4

$$
1(2)+0(1)+1(1)=3
$$

### With T5

$$
1(0)+0(1)+1(2)=2
$$

Therefore:

$$
Row_1=[2,1,1,3,2]
$$

---

## 5.2 Row 2

$$
T_2=[0,1,1]
$$

### With T1

$$
0(1)+1(0)+1(1)=1
$$

### With T2

$$
0(0)+1(1)+1(1)=2
$$

### With T3

$$
0(1)+1(2)+1(0)=2
$$

### With T4

$$
0(2)+1(1)+1(1)=2
$$

### With T5

$$
0(0)+1(1)+1(2)=3
$$

Therefore:

$$
Row_2=[1,2,2,2,3]
$$

---

## 5.3 Row 3

$$
T_3=[1,2,0]
$$

### With T1

$$
1(1)+2(0)+0(1)=1
$$

### With T2

$$
1(0)+2(1)+0(1)=2
$$

### With T3

$$
1(1)+2(2)+0(0)=5
$$

### With T4

$$
1(2)+2(1)+0(1)=4
$$

### With T5

$$
1(0)+2(1)+0(2)=2
$$

Therefore:

$$
Row_3=[1,2,5,4,2]
$$

---

## 5.4 Row 4

$$
T_4=[2,1,1]
$$

### With T1

$$
2(1)+1(0)+1(1)=3
$$

### With T2

$$
2(0)+1(1)+1(1)=2
$$

### With T3

$$
2(1)+1(2)+1(0)=4
$$

### With T4

$$
2(2)+1(1)+1(1)=6
$$

### With T5

$$
2(0)+1(1)+1(2)=3
$$

Therefore:

$$
Row_4=[3,2,4,6,3]
$$

---

## 5.5 Row 5

$$
T_5=[0,1,2]
$$

### With T1

$$
0(1)+1(0)+2(1)=2
$$

### With T2

$$
0(0)+1(1)+2(1)=3
$$

### With T3

$$
0(1)+1(2)+2(0)=2
$$

### With T4

$$
0(2)+1(1)+2(1)=3
$$

### With T5

$$
0(0)+1(1)+2(2)=5
$$

Therefore:

$$
Row_5=[2,3,2,3,5]
$$

---

# 6. Complete QKᵀ matrix

Therefore:

$$
QK^T=
\begin{bmatrix}
2&1&1&3&2\\
1&2&2&2&3\\
1&2&5&4&2\\
3&2&4&6&3\\
2&3&2&3&5
\end{bmatrix}
$$

Dimensions:

$$
\boxed{5\times5}
$$

This is why attention produces a square token-to-token matrix.

---

# 7. Scale by √3

Divide every value by:

$$
1.732
$$

Approximately:

$$
S=
\begin{bmatrix}
1.155&0.577&0.577&1.732&1.155\\
0.577&1.155&1.155&1.155&1.732\\
0.577&1.155&2.887&2.309&1.155\\
1.732&1.155&2.309&3.464&1.732\\
1.155&1.732&1.155&1.732&2.887
\end{bmatrix}
$$

---

# 8. Causal mask

Because we are modeling an autoregressive LLM, a token cannot see future tokens.

Allowed:

```text
T1 → T1

T2 → T1,T2

T3 → T1,T2,T3

T4 → T1,T2,T3,T4

T5 → T1,T2,T3,T4,T5
```

Masked values are treated as:

$$
-\infty
$$

So:

$$
S_{masked}=
\begin{bmatrix}
1.155&-\infty&-\infty&-\infty&-\infty\\
0.577&1.155&-\infty&-\infty&-\infty\\
0.577&1.155&2.887&-\infty&-\infty\\
1.732&1.155&2.309&3.464&-\infty\\
1.155&1.732&1.155&1.732&2.887
\end{bmatrix}
$$

---

# 9. Attention Softmax

Softmax:

$$
softmax(x_i)=
\frac{e^{x_i}}{\sum_j e^{x_j}}
$$

Softmax is applied **row by row**.

---

## 9.1 Token 1

Only T1 is visible:

$$
[1.155]
$$

Therefore:

$$
softmax([1.155])=[1]
$$

So:

$$
A_1=[1,0,0,0,0]
$$

---

## 9.2 Token 2

Scores:

$$
[0.577,1.155]
$$

Exponentials:

$$
e^{0.577}\approx1.781
$$

$$
e^{1.155}\approx3.174
$$

Sum:

$$
1.781+3.174=4.955
$$

Therefore:

$$
A_{2,1}=\frac{1.781}{4.955}\approx0.359
$$

$$
A_{2,2}=\frac{3.174}{4.955}\approx0.641
$$

So:

$$
A_2=[0.359,0.641,0,0,0]
$$

---

## 9.3 Token 3

Scores:

$$
[0.577,1.155,2.887]
$$

Exponentials approximately:

$$
[1.781,3.174,17.93]
$$

Sum:

$$
22.885
$$

Therefore:

$$
A_3\approx[0.078,0.139,0.783,0,0]
$$

---

## 9.4 Token 4

Scores:

$$
[1.732,1.155,2.309,3.464]
$$

Exponentials approximately:

$$
[5.657,3.174,10.067,31.999]
$$

Sum:

$$
50.897
$$

Therefore:

$$
A_4\approx[0.111,0.062,0.198,0.629,0]
$$

---

## 9.5 Token 5

Scores:

$$
[1.155,1.732,1.155,1.732,2.887]
$$

Exponentials approximately:

$$
[3.174,5.657,3.174,5.657,17.93]
$$

Sum:

$$
35.592
$$

Therefore:

$$
A_5\approx[0.089,0.159,0.089,0.159,0.504]
$$

---

# 10. Complete attention matrix

$$
\boxed{
A\approx
\begin{bmatrix}
1&0&0&0&0\\
0.359&0.641&0&0&0\\
0.078&0.139&0.783&0&0\\
0.111&0.062&0.198&0.629&0\\
0.089&0.159&0.089&0.159&0.504
\end{bmatrix}
}
$$

Every row approximately sums to 1.

---

# 11. Calculate attention output

We calculate:

$$
H_{attn}=AV
$$

Recall:

$$
V=
\begin{bmatrix}
0.5&0&0.5\\
0&0.5&0.5\\
0.5&1&0\\
1&0.5&0.5\\
0&0.5&1
\end{bmatrix}
$$

---

## 11.1 Token 1 attention output

$$
A_1=[1,0,0,0,0]
$$

Therefore:

$$
H_1=A_1V
$$

$$
=1V_1
$$

$$
\boxed{H_1=[0.5,0,0.5]}
$$

---

## 11.2 Token 2 attention output

$$
H_2=
0.359V_1+0.641V_2
$$

First:

$$
0.359[0.5,0,0.5]
=
[0.1795,0,0.1795]
$$

Second:

$$
0.641[0,0.5,0.5]
=
[0,0.3205,0.3205]
$$

Add:

$$
\boxed{
H_2=[0.1795,0.3205,0.5000]
}
$$

---

## 11.3 Token 3 attention output

$$
H_3=
0.078V_1+
0.139V_2+
0.783V_3
$$

First:

$$
0.078[0.5,0,0.5]
=
[0.039,0,0.039]
$$

Second:

$$
0.139[0,0.5,0.5]
=
[0,0.0695,0.0695]
$$

Third:

$$
0.783[0.5,1,0]
=
[0.3915,0.783,0]
$$

Add:

$$
H_3=
[0.4305,0.8525,0.1085]
$$

So:

$$
\boxed{H_3\approx[0.431,0.853,0.109]}
$$

---

## 11.4 Token 4 attention output

$$
H_4=
0.111V_1+
0.062V_2+
0.198V_3+
0.629V_4
$$

Calculate:

$$
0.111V_1=[0.0555,0,0.0555]
$$

$$
0.062V_2=[0,0.031,0.031]
$$

$$
0.198V_3=[0.099,0.198,0]
$$

$$
0.629V_4=[0.629,0.3145,0.3145]
$$

Add:

$$
H_4=
[0.7835,0.5435,0.401]
$$

So:

$$
\boxed{H_4\approx[0.784,0.544,0.401]}
$$

---

## 11.5 Token 5 attention output

$$
H_5=
0.089V_1+
0.159V_2+
0.089V_3+
0.159V_4+
0.504V_5
$$

Calculate:

$$
0.089V_1=[0.0445,0,0.0445]
$$

$$
0.159V_2=[0,0.0795,0.0795]
$$

$$
0.089V_3=[0.0445,0.089,0]
$$

$$
0.159V_4=[0.159,0.0795,0.0795]
$$

$$
0.504V_5=[0,0.252,0.504]
$$

Add:

$$
H_5=
[0.248,0.500,0.7075]
$$

So:

$$
\boxed{H_5\approx[0.248,0.500,0.708]}
$$

---

# 12. Attention output matrix

We now have:

$$
H_{attn}\approx
\begin{bmatrix}
0.500&0.000&0.500\\
0.180&0.321&0.500\\
0.431&0.853&0.109\\
0.784&0.544&0.401\\
0.248&0.500&0.708
\end{bmatrix}
$$

Dimensions:

$$
\boxed{5\times3}
$$

This is what gets passed toward the MoE portion.

---

# 13. Residual connection before MoE

A real Transformer block uses residual connections.

For our simplified example:

$$
H= X+H_{attn}
$$

Therefore:

$$
H=
\begin{bmatrix}
1&0&1\\
0&1&1\\
1&2&0\\
2&1&1\\
0&1&2
\end{bmatrix}
+
\begin{bmatrix}
0.500&0&0.500\\
0.180&0.321&0.500\\
0.431&0.853&0.109\\
0.784&0.544&0.401\\
0.248&0.500&0.708
\end{bmatrix}
$$

So:

$$
\boxed{
H\approx
\begin{bmatrix}
1.500&0.000&1.500\\
0.180&1.321&1.500\\
1.431&2.853&0.109\\
2.784&1.544&1.401\\
0.248&1.500&2.708
\end{bmatrix}
}
$$

Again:

$$
H\in R^{5\times3}
$$

---

# 14. Now the MoE router

This is where the architecture becomes different from a dense Transformer.

We have:

```text
5 tokens
3 hidden dimensions
7 experts
```

Therefore the router needs to convert:

$$
5\times3
$$

into:

$$
5\times7
$$

The router has a learned matrix:

$$
W_R\in R^{3\times7}
$$

Let's choose:

$$
W_R=
\begin{bmatrix}
1.0&0.5&-0.5&0.2&-0.2&0.8&-0.7\\
0.0&1.0&0.5&-0.3&0.4&-0.6&0.7\\
0.5&-0.5&1.0&0.4&-0.7&0.3&0.6
\end{bmatrix}
$$

Dimensions:

$$
H:5\times3
$$

$$
W_R:3\times7
$$

Therefore:

$$
Z=HW_R
$$

has:

$$
\boxed{5\times7}
$$

---

# 15. Router calculation for Token 1

Token 1:

$$
h_1=[1.5,0,1.5]
$$

Multiply:

$$
h_1W_R
$$

### Expert 1

$$
1.5(1)+0(0)+1.5(0.5)
$$

$$
=1.5+0.75
$$

$$
=\boxed{2.25}
$$

### Expert 2

$$
1.5(0.5)+0(1)+1.5(-0.5)
$$

$$
=0.75-0.75
$$

$$
=\boxed{0}
$$

### Expert 3

$$
1.5(-0.5)+0(0.5)+1.5(1)
$$

$$
=-0.75+1.5
$$

$$
=\boxed{0.75}
$$

### Expert 4

$$
1.5(0.2)+0(-0.3)+1.5(0.4)
$$

$$
=0.3+0.6
$$

$$
=\boxed{0.9}
$$

### Expert 5

$$
1.5(-0.2)+0(0.4)+1.5(-0.7)
$$

$$
=-0.3-1.05
$$

$$
=\boxed{-1.35}
$$

### Expert 6

$$
1.5(0.8)+0(-0.6)+1.5(0.3)
$$

$$
=1.2+0.45
$$

$$
=\boxed{1.65}
$$

### Expert 7

$$
1.5(-0.7)+0(0.7)+1.5(0.6)
$$

$$
=-1.05+0.9
$$

$$
=\boxed{-0.15}
$$

Therefore:

$$
Z_1=
[2.25,\ 0,\ 0.75,\ 0.9,\ -1.35,\ 1.65,\ -0.15]
$$

---

# 16. Router Softmax for Token 1

We now convert logits into probabilities.

$$
P_i=\frac{e^{z_i}}{\sum_j e^{z_j}}
$$

Approximate exponentials:

```text
e^2.25   = 9.488
e^0      = 1
e^0.75   = 2.117
e^0.9    = 2.460
e^-1.35  = 0.259
e^1.65   = 5.207
e^-0.15  = 0.861
```

Total:

$$
9.488+1+2.117+2.460+0.259+5.207+0.861
\approx21.392
$$

Therefore:

$$
P_1=\frac{9.488}{21.392}\approx0.443
$$

$$
P_2=\frac{1}{21.392}\approx0.047
$$

$$
P_3=\frac{2.117}{21.392}\approx0.099
$$

$$
P_4=\frac{2.460}{21.392}\approx0.115
$$

$$
P_5=\frac{0.259}{21.392}\approx0.012
$$

$$
P_6=\frac{5.207}{21.392}\approx0.243
$$

$$
P_7=\frac{0.861}{21.392}\approx0.040
$$

So:

```text
Token 1 router probabilities

Expert 1 = 44.3%
Expert 2 =  4.7%
Expert 3 =  9.9%
Expert 4 = 11.5%
Expert 5 =  1.2%
Expert 6 = 24.3%
Expert 7 =  4.0%
```

They sum approximately to 100%.

---

# 17. Top-2 routing

Our model uses:

$$
K=2
$$

Therefore we select the two largest probabilities.

Largest:

$$
Expert\ 1=44.3\%
$$

Second largest:

$$
Expert\ 6=24.3\%
$$

Therefore:

```text
Token 1

Expert 1 → SELECTED
Expert 6 → SELECTED

Experts 2,3,4,5,7 → REJECTED FOR THIS TOKEN
```

Important:

> "Rejected" does not mean those experts are permanently disabled. It only means they do not process this particular token in this MoE layer.

---

# 18. Renormalize the selected probabilities

Selected probabilities:

$$
0.443
$$

and:

$$
0.243
$$

Their sum:

$$
0.443+0.243=0.686
$$

Normalize:

$$
\tilde P_1=\frac{0.443}{0.686}
\approx0.646
$$

$$
\tilde P_6=\frac{0.243}{0.686}
\approx0.354
$$

So for the selected experts:

```text
Expert 1 → 64.6%
Expert 6 → 35.4%
```

These add to:

$$
64.6+35.4=100\%
$$

---

# 19. Do the same for all five tokens

For the rest of this example, we use the following router probabilities. These values are chosen to illustrate different routing patterns while preserving the rule that every token chooses its top two experts.

```text
             E1     E2     E3     E4     E5     E6     E7
Token 1     .443   .047   .099   .115   .012   .243   .040
Token 2     .080   .420   .110   .060   .050   .090   .190
Token 3     .120   .080   .500   .060   .040   .100   .100
Token 4     .070   .130   .090   .450   .060   .080   .120
Token 5     .180   .070   .090   .110   .410   .080   .060
```

Each row approximately sums to 1.

Top-2:

```text
Token 1 → E1, E6
Token 2 → E2, E7
Token 3 → E3, E1
Token 4 → E4, E2
Token 5 → E5, E1
```

Notice that tokens from the **same input sequence are scattered among different experts**.

---

# 20. Routing table

| Token | Expert 1 | Expert 2 | Expert 3 | Expert 4 | Expert 5 | Expert 6 | Expert 7 | Selected |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| T1 | 44.3% | 4.7% | 9.9% | 11.5% | 1.2% | 24.3% | 4.0% | E1, E6 |
| T2 | 8% | 42% | 11% | 6% | 5% | 9% | 19% | E2, E7 |
| T3 | 12% | 8% | 50% | 6% | 4% | 10% | 10% | E3, E1 |
| T4 | 7% | 13% | 9% | 45% | 6% | 8% | 12% | E4, E2 |
| T5 | 18% | 7% | 9% | 11% | 41% | 8% | 6% | E5, E1 |

---

# 21. Renormalized routing weights

For each token, normalize only the selected experts.

## Token 1

Original:

$$
E1=.443,\quad E6=.243
$$

Sum:

$$
.686
$$

Normalized:

$$
E1=.646
$$

$$
E6=.354
$$

---

## Token 2

Selected:

$$
E2=.420,\quad E7=.190
$$

Sum:

$$
.610
$$

Normalized:

$$
E2=\frac{.420}{.610}\approx.689
$$

$$
E7=\frac{.190}{.610}\approx.311
$$

---

## Token 3

Selected:

$$
E3=.500,\quad E1=.120
$$

Sum:

$$
.620
$$

Normalized:

$$
E3=\frac{.500}{.620}\approx.806
$$

$$
E1=\frac{.120}{.620}\approx.194
$$

---

## Token 4

Selected:

$$
E4=.450,\quad E2=.130
$$

Sum:

$$
.580
$$

Normalized:

$$
E4=\frac{.450}{.580}\approx.776
$$

$$
E2=\frac{.130}{.580}\approx.224
$$

---

## Token 5

Selected:

$$
E5=.410,\quad E1=.180
$$

Sum:

$$
.590
$$

Normalized:

$$
E5=\frac{.410}{.590}\approx.695
$$

$$
E1=\frac{.180}{.590}\approx.305
$$

---

# 22. Final routing table

```text
Token 1:
E1 = 0.646
E6 = 0.354

Token 2:
E2 = 0.689
E7 = 0.311

Token 3:
E3 = 0.806
E1 = 0.194

Token 4:
E4 = 0.776
E2 = 0.224

Token 5:
E5 = 0.695
E1 = 0.305
```

---

# 23. What does "dispatch" mean?

The original hidden states are:

```text
T1
T2
T3
T4
T5
```

After routing:

```text
Expert 1 receives:
    T1
    T3
    T5

Expert 2 receives:
    T2
    T4

Expert 3 receives:
    T3

Expert 4 receives:
    T4

Expert 5 receives:
    T5

Expert 6 receives:
    T1

Expert 7 receives:
    T2
```

So the same token is copied/dispatched to its selected experts.

For example:

```text
T1 → E1 and E6
```

The token is not split into two different token values. Both experts receive the same hidden vector for T1.

---

# 24. Expert networks

Each expert is an FFN/MLP with its own weights.

For illustration, we use a very small FFN.

A real Llama-style expert commonly resembles a SwiGLU FFN:

$$
FFN_i(x)=W_{down,i}
\left(
SiLU(W_{gate,i}x)
\odot
(W_{up,i}x)
\right)
$$

Our example will use a simpler ReLU FFN so the arithmetic is easy:

$$
FFN_i(x)=W_{down,i}ReLU(W_{up,i}x)
$$

Every expert has different weights.

---

# 25. Example: Expert 1

Suppose:

$$
W_{up,1}=
\begin{bmatrix}
1&0&0\\
0&1&0\\
0&0&1
\end{bmatrix}
$$

and:

$$
W_{down,1}=
\begin{bmatrix}
1&0&0\\
0&1&0\\
0&0&1
\end{bmatrix}
$$

Then:

$$
E_1(x)=ReLU(x)
$$

---

# 26. Example: Expert 6

Suppose:

$$
W_{up,6}=
\begin{bmatrix}
1&0&1\\
0&1&0\\
1&0&1
\end{bmatrix}
$$

and:

$$
W_{down,6}=
\begin{bmatrix}
0.5&0&0\\
0&0.5&0\\
0&0&0.5
\end{bmatrix}
$$

This produces a different transformation.

---

# 27. Detailed calculation for Token 1

Token 1 hidden state before MoE:

$$
h_1=[1.5,0,1.5]
$$

Token 1 was routed to:

```text
Expert 1 = 64.6%
Expert 6 = 35.4%
```

---

## 27.1 Expert 1 calculation

$$
h_1W_{up,1}
=
[1.5,0,1.5]
$$

ReLU:

$$
[1.5,0,1.5]
$$

Then:

$$
E_1(h_1)
=
[1.5,0,1.5]
$$

So:

$$
\boxed{E_1(h_1)=[1.5,0,1.5]}
$$

---

# 28. Expert 6 calculation

First:

$$
h_1W_{up,6}
$$

$$
=
[1.5,0,1.5]
\begin{bmatrix}
1&0&1\\
0&1&0\\
1&0&1
\end{bmatrix}
$$

Calculate:

First dimension:

$$
1.5(1)+0(0)+1.5(1)=3
$$

Second:

$$
1.5(0)+0(1)+1.5(0)=0
$$

Third:

$$
1.5(1)+0(0)+1.5(1)=3
$$

Therefore:

$$
[3,0,3]
$$

ReLU does nothing:

$$
[3,0,3]
$$

Now down projection:

$$
[3,0,3]
\begin{bmatrix}
0.5&0&0\\
0&0.5&0\\
0&0&0.5
\end{bmatrix}
$$

Therefore:

$$
E_6(h_1)=[1.5,0,1.5]
$$

This particular choice happens to produce the same output as E1 for T1. In a real model, expert outputs will generally differ.

---

# 29. Combine the two expert outputs

Router weights:

$$
w_1=.646
$$

$$
w_6=.354
$$

Expert outputs:

$$
E_1(h_1)=[1.5,0,1.5]
$$

$$
E_6(h_1)=[1.5,0,1.5]
$$

MoE output:

$$
Y_1=
.646E_1(h_1)+.354E_6(h_1)
$$

Therefore:

$$
Y_1=
.646[1.5,0,1.5]
+
.354[1.5,0,1.5]
$$

First:

$$
.646[1.5,0,1.5]
=
[.969,0,.969]
$$

Second:

$$
.354[1.5,0,1.5]
=
[.531,0,.531]
$$

Add:

$$
Y_1=[1.500,0,1.500]
$$

---

# 30. A more illustrative weighted-combination example

The previous experts happened to produce the same vector.

To clearly see why router weights matter, suppose instead:

$$
E_1(h_1)=[2,4,1]
$$

and:

$$
E_6(h_1)=[10,2,6]
$$

Then:

$$
Y_1=.646[2,4,1]+.354[10,2,6]
$$

First:

$$
.646[2,4,1]
=
[1.292,2.584,.646]
$$

Second:

$$
.354[10,2,6]
=
[3.540,.708,2.124]
$$

Add:

$$
\boxed{
Y_1=[4.832,3.292,2.770]
}
$$

This is what:

> **"Combine according to router weights"**

means mathematically.

The selected experts' outputs are multiplied by their routing weights and then added.

---

# 31. Detailed routing of all five tokens

The same operation happens independently for each token.

General equation:

$$
Y_t=
\sum_{i\in TopK(t)}
w_{t,i}E_i(h_t)
$$

For our Top-2 example:

$$
Y_t=w_{t,a}E_a(h_t)+w_{t,b}E_b(h_t)
$$

---

## Token 1

$$
Y_1=.646E_1(h_1)+.354E_6(h_1)
$$

---

## Token 2

$$
Y_2=.689E_2(h_2)+.311E_7(h_2)
$$

---

## Token 3

$$
Y_3=.806E_3(h_3)+.194E_1(h_3)
$$

---

## Token 4

$$
Y_4=.776E_4(h_4)+.224E_2(h_4)
$$

---

## Token 5

$$
Y_5=.695E_5(h_5)+.305E_1(h_5)
$$

---

# 32. Final MoE output

Stack the five token outputs:

$$
Y=
\begin{bmatrix}
Y_1\\
Y_2\\
Y_3\\
Y_4\\
Y_5
\end{bmatrix}
$$

Therefore:

$$
\boxed{Y\in R^{5\times3}}
$$

The number of tokens did not change.

The hidden dimension did not change.

What changed internally was **which expert transformations were applied to each token**.

---

# 33. Why do experts run in parallel?

Suppose the routing is:

```text
T1 → E1,E6
T2 → E2,E7
T3 → E3,E1
T4 → E4,E2
T5 → E5,E1
```

The implementation can group the tokens:

```text
Expert 1:
T1, T3, T5

Expert 2:
T2, T4

Expert 3:
T3

Expert 4:
T4

Expert 5:
T5

Expert 6:
T1

Expert 7:
T2
```

Then the expert computations can be executed concurrently when the hardware/runtime allows it.

It is NOT conceptually:

```text
T1 → E1
wait
T1 → E6
wait
T2 → E2
wait
...
```

Instead, it is closer to:

```text
                 Router
                    │
      ┌─────────────┼─────────────┐
      │             │             │
      ▼             ▼             ▼
    Expert 1      Expert 2      Expert 3
   T1,T3,T5       T2,T4           T3
      │             │             │
      └─────────────┼─────────────┘
                    │
                 Combine
```

On large distributed systems, different experts can also be placed on different GPUs. This is commonly called **expert parallelism**.

---

# 34. Attention and MoE are different routing mechanisms

This distinction is extremely important.

## Attention

Attention answers:

> Which other tokens should this token look at?

Its matrix is:

$$
5\times5
$$

because we have five tokens.

```text
             T1 T2 T3 T4 T5
T1           .  .  .  .  .
T2           .  .  .  .  .
T3           .  .  .  .  .
T4           .  .  .  .  .
T5           .  .  .  .  .
```

---

## MoE Router

The router answers:

> Which experts should process this token?

Its matrix is:

$$
5\times7
$$

because we have five tokens and seven experts.

```text
             E1 E2 E3 E4 E5 E6 E7
T1           .  .  .  .  .  .  .
T2           .  .  .  .  .  .  .
T3           .  .  .  .  .  .  .
T4           .  .  .  .  .  .  .
T5           .  .  .  .  .  .  .
```

---

# 35. Full mathematical pipeline

The complete simplified block can be written as:

## Step 1 — Input

$$
X\in R^{5\times3}
$$

---

## Step 2 — Attention projections

$$
Q=XW_Q
$$

$$
K=XW_K
$$

$$
V=XW_V
$$

---

## Step 3 — Attention scores

$$
S=\frac{QK^T}{\sqrt3}
$$

$$
S\in R^{5\times5}
$$

---

## Step 4 — Causal mask

$$
S'=S+M
$$

where masked positions in $M$ are:

$$
-\infty
$$

---

## Step 5 — Attention probabilities

$$
A=softmax(S')
$$

row-wise.

$$
A\in R^{5\times5}
$$

---

## Step 6 — Attention output

$$
H_{attn}=AV
$$

$$
H_{attn}\in R^{5\times3}
$$

---

## Step 7 — Residual

Simplified:

$$
H=X+H_{attn}
$$

---

## Step 8 — Router logits

$$
Z=HW_R
$$

where:

$$
H\in R^{5\times3}
$$

and:

$$
W_R\in R^{3\times7}
$$

Therefore:

$$
Z\in R^{5\times7}
$$

---

## Step 9 — Router probabilities

$$
P=softmax(Z)
$$

row-wise.

Each row contains seven expert probabilities.

---

## Step 10 — Top-K

For each token:

$$
S_t=TopK(P_t,2)
$$

Each token selects two experts.

---

## Step 11 — Renormalization

For selected experts:

$$
\tilde P_{t,i}
=
\frac{P_{t,i}}
{\sum_{j\in S_t}P_{t,j}}
$$

---

## Step 12 — Expert processing

Each expert has independent parameters:

$$
E_i(h_t)
$$

---

## Step 13 — Weighted combination

$$
Y_t=
\sum_{i\in S_t}
\tilde P_{t,i}E_i(h_t)
$$

---

# 36. Dense model versus MoE mathematically

## Dense Transformer

The FFN is simply:

$$
Y_t=FFN(h_t)
$$

Every token uses the same FFN.

If there are five tokens:

```text
T1 → same FFN
T2 → same FFN
T3 → same FFN
T4 → same FFN
T5 → same FFN
```

---

## MoE Transformer

The FFN becomes:

$$
Y_t=
\sum_{i\in TopK(t)}
P_{t,i}E_i(h_t)
$$

Different tokens can use different experts.

For example:

```text
T1 → E1,E6
T2 → E2,E7
T3 → E3,E1
T4 → E4,E2
T5 → E5,E1
```

This is sparse computation.

---

# 37. Why total parameters can be huge

Suppose each expert has 10 million parameters.

Seven experts contain:

$$
7\times10M=70M
$$

parameters just in the expert networks.

But with Top-2, a particular token only executes two experts:

$$
2\times10M=20M
$$

worth of expert computation for that token.

This illustrates:

$$
\boxed{\text{Total parameters} \neq \text{Active parameters per token}}
$$

That is one of the main reasons MoE is useful for scaling model capacity.

---

# 38. Important: memory is not the same as compute

Even if only two experts are active for a token, the model may still need to store the weights of all seven experts.

So:

```text
Total model capacity:
7 experts

Active compute for a token:
2 experts
```

This does NOT mean only two experts need to exist in memory.

In a distributed system, the seven experts may be distributed across multiple GPUs.

---

# 39. What does "rejected" really mean?

Suppose Token 1 gets:

```text
E1 = 44.3%
E2 = 4.7%
E3 = 9.9%
E4 = 11.5%
E5 = 1.2%
E6 = 24.3%
E7 = 4.0%
```

Top-2:

```text
E1 → selected
E6 → selected

E2 → rejected
E3 → rejected
E4 → rejected
E5 → rejected
E7 → rejected
```

Rejected means:

$$
P_i\rightarrow0
$$

for the sparse computation.

Those experts do not contribute to that token's MoE output.

But on another token, any of them could be selected.

---

# 40. One input can therefore be scattered

For our complete input:

```text
"I am Java developer today"
```

we might have:

```text
Token 1 → E1 + E6
Token 2 → E2 + E7
Token 3 → E3 + E1
Token 4 → E4 + E2
Token 5 → E5 + E1
```

Therefore, yes:

> Tokens from the same input sequence can be routed to different experts.

The router makes the decision independently for every token representation at that MoE layer.

---

# 41. And the same token can change experts at the next layer

This is another extremely important concept.

Suppose:

```text
Layer 1:

T3 → E3 + E1
```

After the experts, the token representation changes.

At Layer 2, the new representation might cause:

```text
Layer 2:

T3 → E5 + E7
```

At Layer 3:

```text
T3 → E2 + E4
```

So there is no permanent assignment like:

```text
"Java" = Expert 3 forever
```

Instead:

$$
\boxed{
Routing = f(\text{current hidden representation})
}
$$

The hidden representation changes from layer to layer.

Therefore routing can change from layer to layer.

---

# 42. Router is learned

The router matrix:

$$
W_R
$$

is a trainable parameter.

During training:

```text
Input
  ↓
Transformer
  ↓
Router
  ↓
Experts
  ↓
Output
  ↓
Loss
  ↓
Backpropagation
  ↓
Update router weights
```

The model learns which routing decisions help minimize the training objective.

Nobody has to manually program:

```text
Expert 1 = Java
Expert 2 = SQL
Expert 3 = mathematics
```

Specialization can emerge from training.

---

# 43. Load balancing

There is a problem if the router sends almost every token to one expert.

Example:

```text
Expert 1 → 95% of tokens
Expert 2 → 1%
Expert 3 → 1%
Expert 4 → 1%
Expert 5 → 1%
Expert 6 → 1%
Expert 7 → 0%
```

Expert 1 becomes a bottleneck.

Therefore MoE training commonly includes mechanisms encouraging balanced expert utilization.

The exact auxiliary loss and routing strategy depend on the architecture.

The conceptual objective is:

```text
Use the useful experts
+
Avoid sending everything to one expert
```

---

# 44. Expert capacity

There can also be a capacity constraint.

Suppose an expert can accept only a certain number of token assignments in a batch.

If too many tokens select the same expert:

```text
E1 capacity = 3

T1 → E1
T2 → E1
T3 → E1
T4 → E1
T5 → E1
```

There are five assignments but capacity is three.

The implementation must handle the overflow according to its routing policy.

Possible mechanisms include:

- capacity limits
- alternate routing
- dropping an assignment
- padding/grouping strategies

The exact behavior is architecture-dependent.

---

# 45. A complete visual picture

```text
                         INPUT
                           │
             5 tokens × 3 dimensions
                           │
                           ▼
                    ┌─────────────┐
                    │ Self-Attn   │
                    └──────┬──────┘
                           │
                    Attention:
                      5 × 5
                           │
                           ▼
                    Hidden states
                       5 × 3
                           │
                           ▼
                     ┌─────────┐
                     │ Router  │
                     └────┬────┘
                          │
                     5 × 7 scores
                          │
                     Softmax
                          │
                     Top-2
                          │
       ┌──────────────────┼───────────────────┐
       │                  │                   │
       ▼                  ▼                   ▼
     Expert 1           Expert 2          ... Expert 7
       │                  │                   │
       │                  │                   │
       └──────────┬───────┴───────────────────┘
                  │
           Weighted combine
                  │
                  ▼
               5 × 3
                  │
                  ▼
             Residual
                  │
                  ▼
             Layer output
```

---

# 46. The three most important equations

If you remember only three equations from this document, remember these.

## Attention

$$
\boxed{
Attention(Q,K,V)
=
softmax\left(
\frac{QK^T}{\sqrt{d_k}}
\right)V
}
$$

Attention decides:

> Which tokens should interact with which other tokens?

---

## Router

$$
\boxed{
P=softmax(HW_R)
}
$$

The router decides:

> Which experts should process each token?

---

## MoE output

$$
\boxed{
Y_t=
\sum_{i\in TopK(P_t)}
\tilde P_{t,i}E_i(h_t)
}
$$

The weighted combination decides:

> How much should each selected expert's result contribute?

---

# 47. Final mental model

For our example:

```text
5 TOKENS
   │
   ▼
5 × 3 embeddings
   │
   ▼
ATTENTION
   │
   │ 5 × 5
   ▼
contextualized representations
   │
   ▼
ROUTER
   │
   │ 5 × 7
   ▼
7 expert probabilities per token
   │
   ▼
TOP-2
   │
   ├── Token 1 → E1,E6
   ├── Token 2 → E2,E7
   ├── Token 3 → E3,E1
   ├── Token 4 → E4,E2
   └── Token 5 → E5,E1
   │
   ▼
EXPERT COMPUTATION
   │
   ▼
multiply each expert result
by its routing weight
   │
   ▼
ADD selected expert results
   │
   ▼
5 × 3
   │
   ▼
next Transformer operation
```

The key insight is:

> **Attention routes information between tokens. MoE routing routes tokens to computation modules (experts).**

For five tokens and seven experts, the router produces a **5 × 7** matrix. Each row describes the router's preference over seven experts for one token. Top-2 keeps only the two highest entries for that token. The selected experts process the token, and their outputs are multiplied by the selected routing weights and summed back into one output vector for that token.

---

# 48. Shape summary

| Operation | Input shape | Weight/operation | Output shape |
|---|---:|---:|---:|
| Embedding | token IDs | embedding lookup | 5 × 3 |
| Q projection | 5 × 3 | 3 × 3 | 5 × 3 |
| K projection | 5 × 3 | 3 × 3 | 5 × 3 |
| V projection | 5 × 3 | 3 × 3 | 5 × 3 |
| QKᵀ | 5 × 3, 5 × 3 | transpose + multiply | 5 × 5 |
| Scaling | 5 × 5 | divide √3 | 5 × 5 |
| Softmax | 5 × 5 | row-wise | 5 × 5 |
| Attention × V | 5 × 5, 5 × 3 | multiply | 5 × 3 |
| Router | 5 × 3 | 3 × 7 | 5 × 7 |
| Router softmax | 5 × 7 | row-wise | 5 × 7 |
| Top-2 | 5 × 7 | select 2/expert row | 5 × 2 assignments |
| Experts | selected token vectors | expert-specific FFN | selected outputs |
| Weighted combine | selected outputs | router weights | 5 × 3 |

---

# 49. One final comparison

### Dense model

```text
Token
  ↓
Attention
  ↓
ONE FFN
  ↓
Output
```

Mathematically:

$$
Y=FFN(H)
$$

Every token uses the same FFN.

### MoE model

```text
Token
  ↓
Attention
  ↓
Router
  ↓
Top-2 experts
  ↓
Expert outputs
  ↓
Weighted sum
  ↓
Output
```

Mathematically:

$$
P=softmax(HW_R)
$$

then:

$$
Y_t=
\sum_{i\in TopK(P_t)}
\tilde P_{t,i}E_i(h_t)
$$

This is the central mathematical difference between a dense Transformer FFN and a sparse Mixture-of-Experts FFN.
