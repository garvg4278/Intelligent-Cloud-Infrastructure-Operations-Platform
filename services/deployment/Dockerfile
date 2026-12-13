FROM python:3.15-slim-bookworm

# kubectl and helm so HelmOrchestrator's subprocess calls have something to
# actually invoke. Installed from each project's official method. This
# image alone isn't enough to deploy anything real -- it also needs a
# reachable cluster (a mounted kubeconfig) and the chart, both wired up in
# docker-compose.yml.
# Tool versions are pinned so a rebuild never silently changes the execution
# environment. Bump deliberately (override with --build-arg or edit here).
# Each download is verified against the SHA-256 the vendor publishes for that
# exact release; the build fails if it does not match. kubectl stays within one
# minor version of the EKS control plane (terraform/*/variables.tf).
ARG KUBECTL_VERSION=v1.36.8
ARG HELM_VERSION=v3.22.2

RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends curl ca-certificates && \
    # --- kubectl: exact version, SHA-256 checked against the checksum the
    #     Kubernetes project publishes for that exact release ---
    curl -fsSL -o /tmp/kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl" && \
    curl -fsSL -o /tmp/kubectl.sha256 "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl.sha256" && \
    echo "$(cat /tmp/kubectl.sha256)  /tmp/kubectl" | sha256sum -c - && \
    install -o root -g root -m 0755 /tmp/kubectl /usr/local/bin/kubectl && \
    rm /tmp/kubectl /tmp/kubectl.sha256 && \
    # --- helm: the release tarball for an exact version, checked against the
    #     published .sha256sum. (Replaces `curl .../main/scripts/get-helm-3 | bash`,
    #     which executed whatever the main branch contained at build time.) ---
    curl -fsSL -o "/tmp/helm-${HELM_VERSION}-linux-amd64.tar.gz" "https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz" && \
    curl -fsSL -o /tmp/helm.sha256sum "https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz.sha256sum" && \
    (cd /tmp && sha256sum -c helm.sha256sum) && \
    tar -xzf "/tmp/helm-${HELM_VERSION}-linux-amd64.tar.gz" -C /tmp linux-amd64/helm && \
    install -o root -g root -m 0755 /tmp/linux-amd64/helm /usr/local/bin/helm && \
    rm -rf /tmp/linux-amd64 /tmp/helm-*.tar.gz /tmp/helm.sha256sum && \
    apt-get purge -y curl && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
