# Kubernetes Pod YAML: Mandatory vs Optional Fields

## Minimum Required Pod YAML

This is the smallest valid Pod definition:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
  - name: nginx
    image: nginx
```

These are the **mandatory fields** required for Kubernetes to create a Pod.

---

# Mandatory Fields

| Field                     | Required | Purpose                  |
| ------------------------- | -------- | ------------------------ |
| `apiVersion`              | ✅        | Kubernetes API version   |
| `kind`                    | ✅        | Resource type (`Pod`)    |
| `metadata`                | ✅        | Resource metadata        |
| `metadata.name`           | ✅        | Unique Pod name          |
| `spec`                    | ✅        | Desired state definition |
| `spec.containers`         | ✅        | List of containers       |
| `spec.containers[].name`  | ✅        | Container name           |
| `spec.containers[].image` | ✅        | Container image          |

## Mandatory Structure

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
  - name: nginx
    image: nginx
```

If any of the above mandatory fields are missing, Kubernetes will reject the manifest.

---

# Optional Fields

Everything below is optional and used to customize Pod behavior.

## Metadata Section

```yaml
metadata:
  labels:
    app: hello
  annotations:
    owner: dev-team
  namespace: default
```

Optional fields:

* `labels`
* `annotations`
* `namespace`
* `generateName`
* `ownerReferences`

---

## Container Ports

```yaml
ports:
- containerPort: 80
```

Optional.

Declaring a port does **not** expose it externally. It only documents the port used by the container.

---

## Protocol

```yaml
protocol: TCP
```

Optional.

Default value:

```text
TCP
```

---

## Resource Requests and Limits

```yaml
resources:
  requests:
    memory: "64Mi"
    cpu: "100m"
  limits:
    memory: "128Mi"
    cpu: "200m"
```

Optional.

Used to control CPU and memory allocation.

---

## Environment Variables

```yaml
env:
- name: ENV
  value: dev
```

Optional.

---

## Volume Mounts

```yaml
volumeMounts:
```

Optional.

Used to mount storage into containers.

---

## Volumes

```yaml
volumes:
```

Optional.

Defines storage resources available to the Pod.

---

## Image Pull Policy

```yaml
imagePullPolicy: Always
```

Optional.

Controls when Kubernetes pulls container images.

---

## Restart Policy

```yaml
restartPolicy: Always
```

Optional.

Default for Pods:

```text
Always
```

---

# Analysis of Your YAML

```yaml
apiVersion: v1          # Mandatory
kind: Pod              # Mandatory

metadata:
  name: hello-kubernetes-labeled   # Mandatory
  labels:                          # Optional
    app: hello
    environment: learning
    project: k8s-01

spec:
  containers:
  - name: nginx                    # Mandatory
    image: nginx:alpine            # Mandatory

    ports:                         # Optional
    - containerPort: 80
      protocol: TCP                # Optional

    resources:                     # Optional
      requests:
        memory: "64Mi"
        cpu: "100m"
      limits:
        memory: "128Mi"
        cpu: "200m"
```

---

# Interview Summary

### Mandatory Fields

```yaml
apiVersion
kind

metadata:
  name

spec:
  containers:
  - name
    image
```

### Common Optional Fields

```yaml
labels
annotations
namespace
ports
resources
env
volumeMounts
volumes
imagePullPolicy
restartPolicy
```

A Pod can run successfully with only the mandatory fields. Optional fields provide networking, storage, configuration, security, and resource management capabilities.
