# 🧠 Cross-Entropy Loss — Full Step-by-Step Intuition (Tiny Example)

We will walk through **exact calculations** for a tiny language model setup.

---

# 📦 Setup

- Batch size = 1  
- Sequence length = 3  
- Vocabulary size = 10  

So:
```python
logits.shape = (1, 3, 10)
```

We ignore batch dimension → focus on:
```python
logits.shape = (3, 10)
```

---

# 🔢 Step 1: Example logits (raw model outputs)

Each row = scores for all 10 vocabulary tokens.

```python
logits =
[
  [2.0, 1.0, 0.0, 0.5, 1.5, 0.2, -1.0, 0.3, 0.8, 0.1],   # position 0
  [0.1, 0.2, 2.0, 0.3, 0.4, 1.0, 0.5, -0.5, 0.2, 0.0],   # position 1
  [1.0, 0.5, 0.2, 2.5, 0.1, 0.3, 0.6, 0.0, -0.2, 0.4]    # position 2
]
```

# 🎯 Step 2: Target token IDs

Each position has a correct token index:
```python
targets = [4, 2, 3]  # correct tokens for positions 0, 1, 2
```
Meaning:

| Position | Correct token ID |
| -------- | ---------------- |
| 0        | 4                |
| 1        | 2                |
| 2        | 3                |


⚙️ Step 3: Softmax (position 0 full calculation)

We convert logits → probabilities using:

👉 Softmax:
```python   
softmax(x_i) = exp(x_i) / sum(exp(x_j)) for j in all tokens
```
For position 0:
```python
exp_logits = exp([2.0, 1.0, 0.0, 0.5, 1.5, 0.2, -1.0, 0.3, 0.8, 0.1])
```
Calculating:
```python
exp_logits ≈ [7.39, 2.72, 1.00, 1.65, 4.48, 1.22, 0.37, 1.35, 2.23, 1.11]
```
Sum of exponentials:
```pythonsum_exp = sum(exp_logits) ≈ 22.95
```
Softmax probabilities for position 0:
```python
    probs_pos0 = exp_logits / sum_exp ≈ [0.322, 0.118, 0.044, 0.072, 0.195, 0.053, 0.016, 0.059, 0.097, 0.048]
```
# 🧮 Step 4: Cross-Entropy Loss Calculation

Cross-Entropy Loss for position 0:

for position 0, the target token ID is 4, so we look at the probability assigned to token ID 4:

```python
loss_pos0 = -log(probs_pos0[target_token_id]) = -log(probs_pos0[4]) = -log(0.195) ≈ 1.63
```

We would repeat this process for positions 1 and 2, calculating the softmax probabilities and then the cross-entropy loss for each position based on the target token IDs.

Finally, we would average the losses across all positions to get the final loss for the sequence.   
# 📊 Final Loss Calculation

```python
final_loss = (loss_pos0 + loss_pos1 + loss_pos2) / 3
``` 
This final loss value would be what we use to update our model parameters during training.
# 🧠 Summary    
1. We start with raw logits from the model.  
2. We apply softmax to convert logits into probabilities.  
3. We calculate the cross-entropy loss using the probabilities of the correct tokens.  
4. We average the losses across all positions to get the final loss for the sequence.   This process allows the model to learn to assign higher probabilities to the correct tokens over time.
