# All Workers Listen on the Same Socket

When Gunicorn starts, the master process creates one listening socket (e.g., port 8000).

Then it forks workers:
```scss
Gunicorn Master
    ↓
Shared Listening Socket (port 8000)
    ↓
Worker 1
Worker 2
Worker 3
Worker 4
Worker 5
Worker 6
Worker 7
Worker 8
```
All workers share the same socket.
