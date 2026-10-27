# Kubernetes Networking

A cluster network is the private network that Kubernetes creates so that Pods and Services can communicate with each other.

## Pod-to-Pod Communication
- Pods can communicate with each other across nodes without NAT (Network Address Translation).
- Each Pod gets its own IP address, and containers within a Pod share the same network namespace, meaning they can communicate with each other using `localhost` and share the same port space.
- Pods can communicate with other Pods in the same cluster using their IP addresses or DNS names.
