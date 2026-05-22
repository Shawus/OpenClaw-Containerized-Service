# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Dockerfile — Cloud Solution Proposal Agent (OpenClaw-based)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Strategy: Extend the official pre-built image rather than building from source.
#   - Avoids the memory-intensive pnpm install (OOM on <2GB hosts)
#   - Gets upstream security patches automatically when you bump the tag
#   - Layers only your skills, extensions, and config on top
#
# The official image:
#   - Base: node:24-bookworm-slim
#   - Runs as non-root "node" user (UID 1000)
#   - Uses tini as PID 1 (proper signal handling + zombie reaping)
#   - Listens on port 18789
#   - Health check: /healthz (liveness), /readyz (readiness)
#
# Pin the version for production stability. Check releases at:
#   https://github.com/openclaw/openclaw/pkgs/container/openclaw
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ── Build Argument ────────────────────────────────────────────────────────────
# Pin version here. Override at build time with:
#   docker build --build-arg OPENCLAW_VERSION=2026.5.7 .
ARG OPENCLAW_VERSION=2026.5.7
FROM ghcr.io/openclaw/openclaw:${OPENCLAW_VERSION}

# ── Install Additional System Dependencies ────────────────────────────────────
# Switch to root temporarily for apt operations
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       ca-certificates \
       curl \
       rsync \
       python3-venv \
       python3-pip \
    && rm -rf /var/lib/apt/lists/*

# ── Staging Area ──────────────────────────────────────────────────────────────
# Files go to /opt/openclaw-seed/ first. The entrypoint rsync's them into the
# volume-mounted paths on EVERY boot. This defeats Docker's "populate once"
# behavior for named volumes — image rebuilds always propagate changes.

# Identity files (OpenClaw boot-md hook loads from ~/.openclaw/)
COPY SOUL.md /opt/openclaw-seed/SOUL.md
COPY AGENTS.md /opt/openclaw-seed/AGENTS.md

# Config
COPY openclaw.json /opt/openclaw-seed/openclaw.json

# Skills — go into workspace so the agent can read AND execute them
COPY skills/iEMS_product_offering/ /opt/openclaw-seed/workspace/skills/iEMS_product_offering/

# ── Python Environment for Skill Scripts ──────────────────────────────────────
# Venv lives inside workspace/. Built in staging, synced to volume on boot.
RUN python3 -m venv /opt/openclaw-seed/workspace/.venv \
    && /opt/openclaw-seed/workspace/.venv/bin/pip install --no-cache-dir \
       python-dotenv \
       httpx \
       Pillow \
       playwright \
       python-docx \
       emoji \
       openai \
       azure-storage-blob \
       azure-identity

# Install Playwright's Chromium browser + system deps (headless, no GUI)
# IMPORTANT: Browsers go to /opt/playwright-browsers/ (a non-volume path in the
# image layer). This avoids the issue where volumes hide the cached binaries.
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/playwright-browsers
RUN /opt/openclaw-seed/workspace/.venv/bin/playwright install --with-deps chromium \
    && chmod -R o+rx /opt/playwright-browsers

# Make the venv available on PATH for the node user (agent shell commands)
ENV PATH="/home/node/.openclaw/workspace/.venv/bin:${PATH}"

# Entrypoint wrapper for first-run initialization
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# ── Fix Permissions ───────────────────────────────────────────────────────────
# Staging area must be readable by node user for rsync in entrypoint.
RUN chown -R node:node /opt/openclaw-seed

# Install gosu for secure privilege drop in entrypoint
RUN apt-get update && apt-get install -y --no-install-recommends gosu && rm -rf /var/lib/apt/lists/*

# ── Stay as root — entrypoint fixes volume permissions then drops to node ─────
# Do NOT set USER node here; the entrypoint handles the privilege drop.

# ── Port & Health ─────────────────────────────────────────────────────────────
EXPOSE 18789

HEALTHCHECK --interval=30s --timeout=10s --start-period=300s --retries=3 \
    CMD curl -fsS http://127.0.0.1:18789/healthz || exit 1

# ── Entrypoint ────────────────────────────────────────────────────────────────
# Runs as root initially to fix volume permissions, then drops to node via gosu
ENTRYPOINT ["/entrypoint.sh"]
