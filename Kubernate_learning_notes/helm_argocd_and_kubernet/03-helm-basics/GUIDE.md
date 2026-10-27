# Phase 3: Helm Charts for Package Management

**Estimated Time: 3 hours**

## 🎯 What You'll Learn

- What is Helm?
- Create a Helm chart
- Deploy apps using Helm
- Use Helm values and templates

---

## 📖 1. What is Helm?

**Helm** is the "package manager" for Kubernetes:
- 📦 Packages Kubernetes manifests
- 🔄 Easy updates and rollbacks
- 🎯 Reusable templates
- 📊 Dependency management

Think of it like:
- **npm** for Node.js
- **pip** for Python
- **apt** for Ubuntu

---

## 📊 2. Core Concepts

### Chart 📋
- Package of Kubernetes manifests
- Contains templates and values
- Can be versioned

### Release 🚀
- Running instance of a chart
- Track deployments
- Easy rollbacks

### Repository 📚
- Collection of charts
- Can be public or private

```
Chart (template) → Helm → Release (running app)
```

---

## 🛠️ 3. Create Your First Helm Chart

### Step 1: Generate Chart Structure

```bash
# Create chart (Helm generates files)
helm create my-fastapi-chart

# See the structure
tree my-fastapi-chart
```

### Step 2: Understand the Structure

```
my-fastapi-chart/
├── Chart.yaml              # Chart metadata
├── values.yaml             # Default values
├── charts/                 # Dependencies
├── templates/              # K8s manifests (with variables)
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   ├── configmap.yaml
│   └── ...
└── README.md
```

### Step 3: Update Chart.yaml

Edit: `my-fastapi-chart/Chart.yaml`

```yaml
apiVersion: v2
name: my-fastapi-chart
description: A Helm chart for FastAPI on Kubernetes
type: application
version: 1.0.0
appVersion: 1.0.0
home: https://github.com/example/my-fastapi
sources:
  - https://github.com/example/my-fastapi
keywords:
  - fastapi
  - python
  - kubernetes
maintainers:
  - name: Your Name
    email: your.email@example.com
```

### Step 4: Update values.yaml

Edit: `my-fastapi-chart/values.yaml`

```yaml
# Default image values
replicaCount: 3

image:
  repository: my-fastapi  # Change if using Docker Hub
  pullPolicy: Never       # For local minikube testing
  tag: "v1"

# Service configuration
service:
  type: NodePort
  port: 80
  targetPort: 8000
  nodePort: 30002

# Ingress configuration (optional)
ingress:
  enabled: false
  className: ""
  annotations: {}
  hosts:
    - host: chart-example.local
      paths:
        - path: /
          pathType: ImplementationSpecific
  tls: []

# Resource limits
resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 100m
    memory: 128Mi

# Autoscaling (optional)
autoscaling:
  enabled: false
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 80

# Environment variables
env:
  ENVIRONMENT: production
  DEBUG: "false"

# Health check settings
healthCheck:
  enabled: true
  initialDelaySeconds: 10
  periodSeconds: 5

nodeSelector: {}
tolerations: []
affinity: {}
```

### Step 5: Update Deployment Template

Edit: `my-fastapi-chart/templates/deployment.yaml`

Replace the entire file with:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "my-fastapi-chart.fullname" . }}
  labels:
    {{- include "my-fastapi-chart.labels" . | nindent 4 }}
spec:
  {{- if not .Values.autoscaling.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  selector:
    matchLabels:
      {{- include "my-fastapi-chart.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      labels:
        {{- include "my-fastapi-chart.selectorLabels" . | nindent 8 }}
    spec:
      containers:
      - name: {{ .Chart.Name }}
        image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
        imagePullPolicy: {{ .Values.image.pullPolicy }}
        ports:
        - name: http
          containerPort: {{ .Values.service.targetPort }}
          protocol: TCP
        
        # Environment variables
        env:
        {{- range $key, $value := .Values.env }}
        - name: {{ $key }}
          value: "{{ $value }}"
        {{- end }}
        
        # Probes (health checks)
        {{- if .Values.healthCheck.enabled }}
        readinessProbe:
          httpGet:
            path: /health
            port: http
          initialDelaySeconds: {{ .Values.healthCheck.initialDelaySeconds }}
          periodSeconds: {{ .Values.healthCheck.periodSeconds }}
        
        livenessProbe:
          httpGet:
            path: /health
            port: http
          initialDelaySeconds: {{ add .Values.healthCheck.initialDelaySeconds 5 }}
          periodSeconds: 10
        {{- end }}
        
        # Resources
        resources:
          {{- toYaml .Values.resources | nindent 12 }}
      
      {{- with .Values.nodeSelector }}
      nodeSelector:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.affinity }}
      affinity:
        {{- toYaml . | nindent 8 }}
      {{- end }}
      {{- with .Values.tolerations }}
      tolerations:
        {{- toYaml . | nindent 8 }}
      {{- end }}
```

### Step 6: Update Service Template

Edit: `my-fastapi-chart/templates/service.yaml`

Replace with:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ include "my-fastapi-chart.fullname" . }}
  labels:
    {{- include "my-fastapi-chart.labels" . | nindent 4 }}
spec:
  type: {{ .Values.service.type }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: http
      protocol: TCP
      {{- if eq .Values.service.type "NodePort" }}
      nodePort: {{ .Values.service.nodePort }}
      {{- end }}
      name: http
  selector:
    {{- include "my-fastapi-chart.selectorLabels" . | nindent 4 }}
```

---

## 🚀 4. Deploy with Helm

### Step 1: Validate Chart

```bash
# Check for errors
helm lint my-fastapi-chart

# Preview generated manifests
helm template my-fastapi-chart
```

### Step 2: Install Release

```bash
# Install (creates a release called "my-app")
helm install my-app ./my-fastapi-chart

# List releases
helm list

# Check deployed resources
kubectl get all -l release=my-app

# View release details
helm status my-app
```

### Step 3: Access Your App

```bash
# Get service info
helm get values my-app
helm get manifest my-app

# Access the app
kubectl port-forward svc/my-fastapi-chart 8000:80
curl http://localhost:8000

# Or via NodePort
minikube service my-fastapi-chart --url
```

---

## 🔧 5. Update Deployment with Helm

### Change Values

```bash
# Upgrade with new values
helm upgrade my-app ./my-fastapi-chart \
  --set replicaCount=5 \
  --set env.DEBUG=true

# Or use a custom values file
helm upgrade my-app ./my-fastapi-chart -f custom-values.yaml
```

Create file: `custom-values.yaml`

```yaml
replicaCount: 5

env:
  ENVIRONMENT: staging
  DEBUG: "true"

resources:
  requests:
    cpu: 200m
    memory: 256Mi
  limits:
    cpu: 1000m
    memory: 1Gi
```

Deploy with custom values:

```bash
helm upgrade my-app ./my-fastapi-chart -f custom-values.yaml
kubectl get pods
```

---

## ⏮️ 6. Rollback

```bash
# View release history
helm history my-app

# Rollback to previous version
helm rollback my-app 1

# Check status
helm status my-app
```

---

## 📚 7. Create Helm Repository

### Step 1: Package Chart

```bash
# Create packaged chart (tgz file)
helm package my-fastapi-chart

# Creates: my-fastapi-chart-1.0.0.tgz
```

### Step 2: Create Index

```bash
# Create repository index
helm repo index . --url https://example.com/charts

# This creates: index.yaml (chart metadata)
```

### Step 3: Share Chart

```bash
# Upload files to web server or GitHub Pages:
# - my-fastapi-chart-1.0.0.tgz
# - index.yaml

# Others can then use it:
helm repo add my-repo https://example.com/charts
helm install my-app my-repo/my-fastapi-chart
```

---

## ✅ Checkpoint

After this phase, you should:

- [ ] Understand Helm concepts
- [ ] Create a Helm chart
- [ ] Deploy using Helm
- [ ] Update deployments
- [ ] Understand templating

---

## 📁 Chart File Structure Reference

| File | Purpose |
|------|---------|
| `Chart.yaml` | Chart metadata |
| `values.yaml` | Default configuration |
| `templates/deployment.yaml` | Deployment manifest |
| `templates/service.yaml` | Service manifest |
| `templates/_helpers.tpl` | Helper functions |
| `README.md` | Documentation |

---

## 🧹 Cleanup

```bash
# Uninstall release
helm uninstall my-app

# Verify removal
helm list
kubectl get all
```

---

## 💡 Template Syntax Reference

```yaml
# Variables
{{ .Values.replicaCount }}        # Access values
{{ .Chart.Name }}                 # Access chart info
{{ include "helper" . }}          # Use helpers

# Loops
{{- range .Values.env }}
- name: {{ . }}
{{- end }}

# Conditions
{{- if .Values.healthCheck.enabled }}
healthCheck: true
{{- end }}

# Indentation
{{- toYaml .Values | nindent 8 }}
```

---

**Ready for Phase 4? Let's automate with ArgoCD!** 🎯
