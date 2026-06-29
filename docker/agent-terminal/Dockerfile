FROM ubuntu:26.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    bash \
    ca-certificates \
    curl \
    docker-cli \
    git \
    iproute2 \
    jq \
    less \
    nano \
    openssh-client \
    ripgrep \
    tmux \
    ttyd \
    vim-tiny \
  && rm -rf /var/lib/apt/lists/*

RUN if getent passwd 1000 >/dev/null; then \
      existing="$(getent passwd 1000 | cut -d: -f1)"; \
      usermod -l agent "$existing"; \
      groupmod -n agent "$existing" || true; \
      usermod -d /home/agent -m agent; \
    else \
      useradd -m -u 1000 -s /bin/bash agent; \
    fi \
  && usermod -aG docker agent \
  && mkdir -p /workspace \
  && chown -R agent:agent /workspace

COPY entrypoint.sh /usr/local/bin/agent-terminal-entrypoint
RUN chmod +x /usr/local/bin/agent-terminal-entrypoint

USER agent
WORKDIR /workspace/kxbrain-host/kxbrain

EXPOSE 7682

ENTRYPOINT ["/usr/local/bin/agent-terminal-entrypoint"]
