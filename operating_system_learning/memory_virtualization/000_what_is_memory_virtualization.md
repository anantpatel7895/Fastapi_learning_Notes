# Memory Virtualization

Each process gets its **own private, isolated, continuous view of memory** — regardless of physical RAM layout.

# Virtual Address Space (VAS)

Spot on! While the **Virtual Address Space (VAS)** is a logical "map," it doesn't just exist in the air—it is actively managed using data stored in your RAM. 

> Virtual address space = range of possible addresses
> Page tables = stored mapping for some of those addresses
> Physical RAM = actual memory hardware

## Exmaple

All processes get the same virtual address range layout.

```code
0x0000000000000000  →  user space start
...
0x00007fffffffffff  →  user space end
--------------------------------------
0xffff800000000000  →  kernel space start
...
0xffffffffffffffff  →  top
```

That layout (user low, kernel high) is the same for every process.

The CPU architecture + OS define that.

