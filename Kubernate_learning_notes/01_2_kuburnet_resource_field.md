# Kubernetes Resources Quick Cheat Sheet

## Request vs Limit

### Request

The minimum resources Kubernetes reserves for a container.

```yaml
requests:
  memory: "64Mi"
  cpu: "100m"
```

Meaning:

```text
Reserve:
- 64 MB RAM
- 0.1 CPU core
```

Used by the Scheduler to decide where the Pod can run.

---

### Limit

The maximum resources a container is allowed to use.

```yaml
limits:
  memory: "128Mi"
  cpu: "200m"
```

Meaning:

```text
Allow up to:
- 128 MB RAM
- 0.2 CPU core
```

If exceeded:

| Resource     | Result                               |
| ------------ | ------------------------------------ |
| Memory Limit | Container is killed (OOMKilled)      |
| CPU Limit    | Container is throttled (slowed down) |

---

## Memory Cheat Sheet

```text
64Mi   ≈ 64 MB
128Mi  ≈ 128 MB
256Mi  ≈ 256 MB
512Mi  ≈ 512 MB
1Gi    ≈ 1024 MB (1 GB)
2Gi    ≈ 2048 MB (2 GB)
4Gi    ≈ 4096 MB (4 GB)
```

Units:

```text
Mi = Mebibyte
Gi = Gibibyte

1024Mi = 1Gi
```

---

## CPU Cheat Sheet

```text
1000m = 1 CPU core
500m  = 0.5 CPU
250m  = 0.25 CPU
200m  = 0.2 CPU
100m  = 0.1 CPU
50m   = 0.05 CPU
```

Units:

```text
m = millicpu

1000m = 1 CPU
```

---

## Example

```yaml
resources:
  requests:
    memory: "64Mi"
    cpu: "100m"

  limits:
    memory: "128Mi"
    cpu: "200m"
```

Meaning:

```text
Guaranteed:
- 64 MB RAM
- 0.1 CPU

Maximum Allowed:
- 128 MB RAM
- 0.2 CPU
```

Visual Representation:

```text
Memory
64Mi -------------------- 128Mi
 ^ Request                ^ Limit

CPU
100m -------------------- 200m
 ^ Request                ^ Limit
```

---

## Interview One-Liner

```text
Request = Guaranteed minimum resources reserved for the container.

Limit = Maximum resources the container can consume.
```

Memory limit exceeded → OOMKilled

CPU limit exceeded → Throttled
