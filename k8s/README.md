# Kubernetes Deployment for Terraform Builder

This directory contains Kubernetes manifests for deploying the Terraform Builder application.

## Files

- **deployment.yaml**: Kubernetes Deployment and Service definitions
- **configmap.yaml**: Application configuration
- **README.md**: This file

## Prerequisites

- Kubernetes cluster (v1.20+)
- kubectl configured to access your cluster
- Docker image built and available

## Building the Docker Image

Build the Docker image from the project root:

```bash
# Build the image
docker build -t terraform-builder:latest .

# Tag for your registry (if pushing to a registry)
docker tag terraform-builder:latest <your-registry>/terraform-builder:latest

# Push to registry (optional)
docker push <your-registry>/terraform-builder:latest
```

## Deployment Steps

### 1. Apply ConfigMap

```bash
kubectl apply -f k8s/configmap.yaml
```

### 2. Deploy Application

```bash
kubectl apply -f k8s/deployment.yaml
```

### 3. Verify Deployment

```bash
# Check deployment status
kubectl get deployments terraform-builder

# Check pods
kubectl get pods -l app=terraform-builder

# Check service
kubectl get service terraform-builder

# View logs
kubectl logs -l app=terraform-builder --tail=100 -f
```

## Accessing the Application

### LoadBalancer Service

If using a cloud provider with LoadBalancer support:

```bash
# Get the external IP
kubectl get service terraform-builder

# Access the application
# http://<EXTERNAL-IP>
```

### NodePort (Alternative)

To use NodePort instead of LoadBalancer, modify the service in `deployment.yaml`:

```yaml
spec:
  type: NodePort
  ports:
  - port: 80
    targetPort: 5002
    nodePort: 30080  # Optional: specify port
```

Then access via: `http://<NODE-IP>:30080`

### Port Forwarding (Development)

For local testing:

```bash
kubectl port-forward service/terraform-builder 8080:80
```

Access at: `http://localhost:8080`

## Scaling

Scale the deployment:

```bash
# Scale to 3 replicas
kubectl scale deployment terraform-builder --replicas=3

# Auto-scale based on CPU
kubectl autoscale deployment terraform-builder --min=2 --max=5 --cpu-percent=80
```

## Configuration

### Environment Variables

Modify environment variables in `deployment.yaml`:

```yaml
env:
- name: PORT
  value: "5002"
- name: DEBUG
  value: "False"
```

### ConfigMap

Update application configuration in `configmap.yaml` and reapply:

```bash
kubectl apply -f k8s/configmap.yaml
kubectl rollout restart deployment/terraform-builder
```

## Health Checks

The deployment includes:

- **Liveness Probe**: Checks if the application is running
- **Readiness Probe**: Checks if the application is ready to serve traffic

Both probes use the `/api/health` endpoint.

## Resource Management

Current resource limits:

- **Requests**: 256Mi memory, 250m CPU
- **Limits**: 512Mi memory, 500m CPU

Adjust in `deployment.yaml` based on your needs:

```yaml
resources:
  requests:
    memory: "256Mi"
    cpu: "250m"
  limits:
    memory: "512Mi"
    cpu: "500m"
```

## Troubleshooting

### Check Pod Status

```bash
kubectl describe pod <pod-name>
```

### View Logs

```bash
# All pods
kubectl logs -l app=terraform-builder

# Specific pod
kubectl logs <pod-name>

# Follow logs
kubectl logs -f <pod-name>
```

### Check Events

```bash
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Access Pod Shell

```bash
kubectl exec -it <pod-name> -- /bin/bash
```

## Cleanup

Remove all resources:

```bash
kubectl delete -f k8s/deployment.yaml
kubectl delete -f k8s/configmap.yaml
```

## Production Considerations

### 1. Use Ingress

For production, use an Ingress controller instead of LoadBalancer:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: terraform-builder-ingress
spec:
  rules:
  - host: terraform-builder.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: terraform-builder
            port:
              number: 80
```

### 2. Add TLS/SSL

```yaml
spec:
  tls:
  - hosts:
    - terraform-builder.example.com
    secretName: terraform-builder-tls
```

### 3. Use Persistent Storage

For output files, consider using PersistentVolumeClaim:

```yaml
volumes:
- name: output-volume
  persistentVolumeClaim:
    claimName: terraform-builder-pvc
```

### 4. Add Resource Quotas

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: terraform-builder-quota
spec:
  hard:
    requests.cpu: "2"
    requests.memory: 2Gi
    limits.cpu: "4"
    limits.memory: 4Gi
```

### 5. Network Policies

Implement network policies for security:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: terraform-builder-netpol
spec:
  podSelector:
    matchLabels:
      app: terraform-builder
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector: {}
    ports:
    - protocol: TCP
      port: 5002
```

## Monitoring

### Prometheus Metrics

Add Prometheus annotations to the deployment:

```yaml
metadata:
  annotations:
    prometheus.io/scrape: "true"
    prometheus.io/port: "5002"
    prometheus.io/path: "/metrics"
```

### Logging

Configure centralized logging (e.g., ELK stack, Loki) to collect logs from all pods.

## Support

For issues or questions, refer to the main project README.md or open an issue in the repository.