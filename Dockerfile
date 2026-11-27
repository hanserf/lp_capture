FROM ghcr.io/open-webui/open-terminal

ARG DEBIAN_FRONTEND=noninteractive
ARG USER_UID=1000
ARG USER_GID=1000
ARG NRFX_TAG=v4.7.1
USER root

RUN apt-get update && apt-get install -y --no-install-recommends \
    bash \
    ca-certificates \
    cmake \
    curl \
    git \
    python3 \
    python3-pip \
    python3-setuptools \
    python3-venv \
    build-essential \
    && rm -rf /var/lib/apt/lists/*



USER user
RUN mkdir -p /home/user/.local/share \
    && mkdir -p /home/user/.local/share/opencode/log \
    && chown -R user:user /home/user/.local \
    && chown -R user:user /home/user/.local/share/

# Install OpenCode CLI using the official installation script
USER user
WORKDIR /home/user
RUN curl -fsSL https://opencode.ai/v2/install | bash

ENV PATH="/home/user/.opencode/bin:${PATH}"
# Set the working directory for your project
WORKDIR /tmp/develop

USER user
# Default command to keep the container alive or launch opencode
#CMD ["/bin/bash"]
