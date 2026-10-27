# What is Kubernetes?

A **Kubernetes cluster** is one or more machines with Kubernetes installed. The machines can be **physical servers**, **virtual machines (VM)**, **cloud instances**, your laptop, Raspberry Pis, and more. Installing Kubernetes on these machines and connecting them together creates a Kubernetes cluster. You can then deploy applications to the cluster.

# Nodes = Machines

- We normally refer to **machines** in a Kubernetes cluster as **nodes**.
- Speaking of nodes, a Kubernetes cluster has two types of nodes:
    • **Master nodes**: These nodes control and manage the cluster. They are responsible for the global state of the cluster, scheduling applications, and managing the API server.
    • **Worker nodes**: These nodes run the applications and workloads. They are managed by the master nodes and communicate with them to receive instructions and report status.

# Control plane (formerly called "master node")

Runs Kubernetes core components:
- API server
- scheduler
- controller manager
- etcd
- Lives inside the Docker Desktop Linux VM

# Pods = Containers wrapper
- Although Kubernetes orchestrates and runs containers, these containers must be
wrapped in a Kubernetes construct called a Pod.
- A Pod is a lightweight wrapper around a container. In fact, we sometimes use
the terms container and Pod interchangeably.    

### A Pod can contain:
- one container (most common)
- multiple containers

Example:
```text
Pod-A
   └── Container: nginx
```
Or
```text
Pod-B
   ├── Container: app
   └── Container: logger
```
```text
Pod-A
   ├── Container: app
   └── Container: logger
```


IMPORTANT:
- The Traffic Rule: An HTTPS request will only reach your FastAPI app if you place a Reverse Proxy (like Nginx), an AWS Load Balancer, or an OS routing rule (iptables) in the middle to translate the incoming internet traffic from Port 443 to your application's Port 8005.