# Kubernetes Deployment: Mandatory vs Optional Fields

## Minimum Required Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
    
metadata:
  name: my-deployment

spec:
  selector:
    matchLabels:
      app: my-app

  template:
    metadata:
      labels:
        app: my-app

    spec:
      containers:
      - name: my-container
        image: nginx
```

---

## Mandatory Fields

| Field                           | Required | Purpose                                |
| ------------------------------- | -------- | -------------------------------------- |
| `apiVersion`                    | ✅        | API version                            |
| `kind`                          | ✅        | Resource type (`Deployment`)           |
| `metadata`                      | ✅        | Resource metadata                      |
| `metadata.name`                 | ✅        | Deployment name                        |
| `spec`                          | ✅        | Deployment specification               |
| `spec.selector`                 | ✅        | Selects Pods managed by the Deployment |
| `spec.selector.matchLabels`     | ✅        | Labels used to identify Pods           |
| `spec.template`                 | ✅        | Pod template                           |
| `spec.template.metadata.labels` | ✅        | Labels assigned to Pods                |
| `spec.template.spec`            | ✅        | Pod specification                      |
| `spec.template.spec.containers` | ✅        | List of containers                     |
| `containers[].name`             | ✅        | Container name                         |
| `containers[].image`            | ✅        | Container image                        |

---

## Optional Fields

### Deployment Labels

```yaml
metadata:
  labels:
    app: fastapi
    project: k8s-02
```

Purpose:

* Organization
* Filtering
* Resource grouping

---

### Replicas

```yaml
replicas: 1
```

Purpose:

* Number of Pod replicas to maintain

Default:

```yaml
replicas: 1
```

---

### Additional Pod Labels

```yaml
template:
  metadata:
    labels:
      app: fastapi
      version: v1
      tier: backend
```

Purpose:

* Service selection
* Monitoring
* Filtering

---

### Image Pull Policy

```yaml
imagePullPolicy: IfNotPresent
```

Options:

```yaml
Always
IfNotPresent
Never
```

Purpose:

* Controls when container images are pulled

---

### Container Ports

```yaml
ports:
- containerPort: 8000
  name: http
```

Purpose:

* Documents application ports
* Used by Services and probes

Note:

* Does **not** expose the application externally

---

### Environment Variables

```yaml
env:
- name: ENVIRONMENT
  value: "development"
```

Purpose:

* Application configuration
* Container-specific settings

---

### Resource Requests and Limits

```yaml
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"

  limits:
    memory: "256Mi"
    cpu: "200m"
```

Purpose:

* Resource reservation
* Resource restriction

#### Requests

Guaranteed minimum resources:

```text
Memory: 128Mi
CPU: 100m
```

#### Limits

Maximum allowed resources:

```text
Memory: 256Mi
CPU: 200m
```

---

### Liveness Probe

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
```

Purpose:

* Determines whether the application is alive

If it fails repeatedly:

```text
Container Restarted
```

---

### Readiness Probe

```yaml
readinessProbe:
  httpGet:
    path: /health
    port: 8000
```

Purpose:

* Determines whether the application is ready to receive traffic

If it fails:

```text
Pod Running
But
No Traffic Routed
```

---

## Mandatory vs Optional Summary

### Mandatory

```yaml
apiVersion
kind

metadata:
  name

spec:
  selector:
    matchLabels

  template:
    metadata:
      labels

    spec:
      containers:
      - name
        image
```

---

### Common Optional Fields

```yaml
metadata.labels
spec.replicas
template.metadata.labels
imagePullPolicy
ports
env
resources
livenessProbe
readinessProbe
volumeMounts
volumes
nodeSelector
affinity
tolerations
securityContext
```

---

## Interview Answer

A Deployment requires:

```yaml
apiVersion
kind
metadata.name
spec.selector.matchLabels
spec.template.metadata.labels
spec.template.spec.containers[].name
spec.template.spec.containers[].image
```

Everything else (`replicas`, `env`, `resources`, `ports`, `probes`, `labels`, etc.) is optional and used to customize the behavior of the Pods managed by the Deployment.
