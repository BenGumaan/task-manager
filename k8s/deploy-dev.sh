#!/usr/bin/env bash
# Builds the images and deploys the whole app to the kind cluster on your computer.
# You can run it again after every change.
set -euo pipefail # stop at the first error
cd "$(dirname "$0")/.."

CLUSTER=task-manager
ENVOY_GATEWAY_VERSION=v1.10.1
SECRETS=k8s/overlays/dev/secrets.env

# Always name the cluster, so this script can never change another cluster by accident.
k() { kubectl --context "kind-$CLUSTER" "$@"; }
app() { k --namespace task-manager "$@"; }

if ! grep -qx "$CLUSTER" <<< "$(kind get clusters 2>/dev/null)"; then
  echo "==> Creating the cluster"
  kind create cluster --config k8s/kind-cluster.yaml --wait 120s
fi

if [ ! -f "$SECRETS" ]; then
  echo "==> Creating $SECRETS with random values"
  (umask 077 && printf 'POSTGRES_PASSWORD=%s\nSECRET_KEY=%s\n' \
    "$(openssl rand -hex 16)" "$(openssl rand -hex 32)" > "$SECRETS")
fi

echo "==> Building the images and loading them into the cluster"
docker build --quiet --tag task-manager-backend:dev backend
docker build --quiet --tag task-manager-frontend:dev frontend
kind load docker-image --name "$CLUSTER" task-manager-backend:dev task-manager-frontend:dev

echo "==> Installing Envoy Gateway"
k apply --server-side --filename \
  "https://github.com/envoyproxy/gateway/releases/download/$ENVOY_GATEWAY_VERSION/install.yaml" >/dev/null
k wait --namespace envoy-gateway-system --timeout=180s --for=condition=Available deployment/envoy-gateway

echo "==> Deploying the app"
# A Job cannot be changed, so remove the old one. The database is not touched.
app delete job migrate --ignore-not-found
first_time=true
if app get deployment backend >/dev/null 2>&1; then first_time=false; fi
k apply --kustomize k8s/overlays/dev
if [ "$first_time" = false ]; then
  # The tag is always "dev", so Kubernetes cannot see that the image is new. Tell it.
  app rollout restart deployment/backend deployment/frontend
fi

app rollout status statefulset/db --timeout=180s
app wait --for=condition=Complete job/migrate --timeout=180s
app rollout status deployment/backend --timeout=180s
app rollout status deployment/frontend --timeout=180s
app wait --for=condition=Programmed gateway/gateway --timeout=180s

echo "==> Ready: http://localhost:8081"
