KIND local deployment for the forecast app

Follow these steps (automated option available via script):

Manual quick steps

1) Create the cluster

```bash
kind create cluster --name forecast-cluster --config k8s/kind/kind-config.yaml
```

Verify nodes:

```bash
kubectl get nodes
# Expect: 1 control-plane, 2 worker
```

2) Build the Docker image (from repo root):

```bash
docker build -t my-forecast-app:1.0 .
```

3) Load the image into kind:

```bash
kind load docker-image my-forecast-app:1.0 --name forecast-cluster
```

4) Apply manifests:

```bash
kubectl apply -f k8s/kind/deployment.yaml
kubectl apply -f k8s/kind/service.yaml
kubectl apply -f k8s/kind/hpa.yaml
```

5) Install metrics-server (needed for HPA):

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

6) Patch metrics-server for kind (edit manually or run):

```bash
kubectl -n kube-system edit deployment metrics-server
```

Add the following arg to the container `metrics-server` args array:

- --kubelet-insecure-tls

Save and exit.

Verify metrics-server works:

```bash
kubectl top nodes
```

7) Check HPA and scale test

Start watching pods:

```bash
kubectl get pods -w
```

Run a stress test from host (after retrieving NodePort):

```bash
# find nodeport
kubectl get svc forecast-service
# Example output: 80:31234/TCP -> use 31234
wrk -t4 -c200 -d60s http://localhost:31234/predict
```

Expected: CPU rises and new pods appear (HPA scales up).

Automated option

Make the script executable and run from repository root:

```bash
chmod +x scripts/deploy_kind.sh
./scripts/deploy_kind.sh
```

Notes

- If your app listens on a port different from 5000, edit `k8s/kind/deployment.yaml` and `k8s/kind/service.yaml` before applying.
- `wrk` must be installed on the host to run the stress test.
