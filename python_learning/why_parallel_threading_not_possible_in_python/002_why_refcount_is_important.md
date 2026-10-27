# What Problem Does It Solve?

It solves the problem of:
> Automatically managing memory without the programmer manually freeing memory.

In lower-level languages like:
```code
C
C++
```
You must manually allocate and free memory.

In Python:
```python
x = [1,2,3]
# use x
# done using x
```
No `free()` needed. Python handles it.

# 🔹 But There’s a Problem (Circular References)

Reference counting cannot handle circular references alone.

Example:
```python
a = []
b = []

a.append(b)
b.append(a)
```
Now:
```code
a references b

b references a
```
Even if you delete both:
```code
del a
del b
```
They still reference each other → refcount never becomes 0 ❌

# How Python Solves This

Python has a secondary Garbage Collector (GC) to detect and clean circular references.

So Python uses:
```code
Reference counting (primary) - run immediately as refcount = 0
Garbage collector (for cycles) - run periodically
```