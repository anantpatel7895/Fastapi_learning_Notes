# Kubernetes Pods

## IMPORTANT:
- A Pod is the smallest deployable unit in Kubernetes.
- 






# Problem with Pods

### Pods are ephemeral:

- they can restart
- they can move to another node
- their IP changes

> So directly calling Pod IPs is unreliable.

Example:
```text
Pod IP today:     10.1.1.5
Pod IP after restart: 10.1.2.9
```
That’s why Kubernetes uses **Services**.


