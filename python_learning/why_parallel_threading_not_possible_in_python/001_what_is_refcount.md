# Reference Counting (refcount) in Python — Detailed Guide

## 1. What is Reference Counting?

In CPython (the standard Python implementation), **reference counting** is the primary memory management technique.

> Every Python object keeps track of how many references point to it.  
> When the reference count becomes 0, the object is immediately destroyed.

Internally (simplified C structure):

```c
typedef struct {
    Py_ssize_t ob_refcnt;   // reference count
    PyTypeObject *ob_type;  // type information
} PyObject;
```

Every object in Python starts with this header.

---

# Why Refcount Is Important
## 1️⃣ Immediate Memory Cleanup

Objects are destroyed as soon as they are no longer used.
Unlike some languages, Python does not wait for a periodic cleanup (mostly).

## 2️⃣ Prevents Memory Leaks (Mostly)

It ensures memory is reclaimed quickly when objects are no longer referenced.

## 3️⃣ Makes CPython Efficient

The main Python implementation (CPython) relies heavily on reference counting for fast memory management.

