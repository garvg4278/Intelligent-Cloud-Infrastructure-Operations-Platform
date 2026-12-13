FROM python:3.12-slim-bookworm

# Tool versions are pinned so a rebuild never silently changes the execution
# environment. Bump deliberately (override with --build-arg or edit here).
# Each download is verified against the SHA-256 the vendor publishes for that
# exact release; the build fails if it does not match. kubectl stays within one
# minor version of the EKS control plane (terraform/*/variables.tf).
ARG KUBECTL_VERSION=v1.36.6
ARG HELM_VERSION=v3.22.1
ARG TERRAFORM_VERSION=1.17.1

# Everything TerraformCLI, AnsibleRunner, and (for post-provision sanity
# checks) kubectl/helm shell out to. This image alone isn't enough to
# provision anything real -- it also needs real AWS credentials and a
# reachable AWS account, both wired up in docker-compose.yml. Same
# "installed from each project's official method" approach as the
# deployment service's Dockerfile for kubectl/helm; terraform and the SSM
# plugin follow the same pattern here. (The SSM plugin is still fetched as
# "latest": AWS publishes no per-release checksum file to verify against.)
RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends \
        curl ca-certificates unzip gnupg jq && \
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
    # --- terraform: exact version, zip checked against the vendor's published
    #     SHA256SUMS for that release (terraform/*/versions.tf requires >= 1.10) ---
    curl -fsSL -o "/tmp/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" && \
    curl -fsSL -o /tmp/terraform.sums "https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}/terraform_${TERRAFORM_VERSION}_SHA256SUMS" && \
    (cd /tmp && grep " terraform_${TERRAFORM_VERSION}_linux_amd64.zip\$" terraform.sums | sha256sum -c -) && \
    unzip -q "/tmp/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" -d /usr/local/bin && \
    rm "/tmp/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" /tmp/terraform.sums && \
    # --- AWS Session Manager plugin -- required on the controller side for
    #     Ansible's amazon.aws.aws_ssm connection plugin to work at all, see
    #     ansible/README.md for why every host this reaches goes over SSM ---
    curl -fsSL -o /tmp/session-manager-plugin.deb "https://s3.amazonaws.com/session-manager-downloads/plugin/latest/ubuntu_64bit/session-manager-plugin.deb" && \
    dpkg -i /tmp/session-manager-plugin.deb && \
    rm /tmp/session-manager-plugin.deb && \
    apt-get purge -y curl gnupg && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    # awscli + ansible-core + the collections ansible/requirements.yml
    # declares -- baked into the image at build time rather than installed
    # at container start, so a provision/destroy run never needs network
    # access for anything except reaching AWS itself.
    pip install --no-cache-dir awscli "ansible-core>=2.17,<2.19" boto3 botocore && \
    ansible-galaxy collection install amazon.aws community.general ansible.posix

COPY . .

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
