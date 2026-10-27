# ⭐ “Calling an async function creates a coroutine, NOT a running task.”


## 📘 1. Calling an async function DOES NOT run it
### Normal function
```python
def hello():
    print("Hello")

hello()   # << runs immediately
```
### Async function
```python
async def hello():
    print("Hello")

hello()   # DOES NOT run the print
```
### Why?

- Because async functions return a coroutine object.

### ✔ Example Demonstration
```python
async def demo():
    print("Running demo")

c = demo()
print(c)
```

### Output:
```python
<coroutine object demo at 0x...>
```

No "Running demo" printed.

- ✔ function body not executed
- ✔ coroutine created but not scheduled
- ✔ not part of the event loop yet

## 📘 2. Coroutine ≠ Task
### ❌ Coroutine (not running)
- Just a “recipe” for asynchronous code
- Does nothing until awaited or scheduled
- Waiting to be put on the event loop

### ✔ Task (running)
- Created via asyncio.create_task() or asyncio.gather()
- Managed by the event loop
- Will run concurrently

## 📘 3. When does the coroutine start RUNNING?
### ✔ When you do:
```python
await coroutine


or

asyncio.create_task(coroutine)


or

asyncio.gather(coroutine1, coroutine2, ...)

```
This is the moment the event loop starts executing code inside the async function.

# 4. Full Example (Shows EXACT behavior)

```python
import asyncio

async def fetch(i):
    print(f"Fetch started: {i}")
    await asyncio.sleep(1)
    print(f"Fetch finished: {i}")

async def main():
    print("Creating coroutines...")
    coro_list = [fetch(i) for i in range(3)]

    print("No output from fetch yet — nothing has run.")
    print("Now scheduling them with gather...\n")

    await asyncio.gather(*coro_list)

asyncio.run(main())
```

## OUTPUP
```python
Creating coroutines...
No output from fetch yet — nothing has run.
Now scheduling them with gather...

Fetch started: 0
Fetch started: 1
Fetch started: 2
Fetch finished: 0
Fetch finished: 1
Fetch finished: 2
```