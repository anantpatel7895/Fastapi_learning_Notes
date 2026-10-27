# How a Request Is Assigned (OS Does the Load Balancing)

When a new HTTP request arrives, the kernel receives the connection and all workers are waiting (accept()) on the same socket. The OS wakes one worker to handle the request. This is often called the **thundering herd accept model**, though modern kernels optimize it.   

When a new HTTP request arrives:
- The kernel receives the connection
- All workers are waiting (accept()) on the same socket
- The OS wakes one worker
- That worker handles the request

```scss
Incoming Request
      ↓
Kernel socket queue
      ↓
Worker chosen by OS
      ↓
Worker processes request
```
This is often called the **thundering herd accept model**, though modern kernels optimize it.