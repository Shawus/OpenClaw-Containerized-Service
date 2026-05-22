#!/bin/bash
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# entrypoint.sh — OpenClaw Gateway Entrypoint Wrapper
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#
# PURPOSE:
#   1. Sync files from the image staging area (/opt/openclaw-seed/) into the
#      volume-mounted state dir — this defeats Docker named-volume "populate
#      once" behavior so image rebuilds always propagate changes.
#   2. Write exec-approvals policy (YOLO for Docker).
#   3. Validate env vars and launch the gateway.
#
# WHY STAGING + SYNC?
#   Docker named volumes only copy image contents on FIRST creation.
#   Subsequent `docker compose build` updates the image layers but the volumes
#   still hold old data. By keeping canonical files in /opt/openclaw-seed/ and
#   rsync-ing on every boot, we guarantee the latest image content wins.
#
# WHAT IS SYNCED:
#   - openclaw.json (config, always overwritten from image)
#   - SOUL.md, AGENTS.md (identity files)
#   - workspace/skills/ (skill code + scripts)
#   - workspace/.venv/ (Python environment with all packages)
#
# WHAT IS PRESERVED (not overwritten):
#   - workspace/reports/ (runtime outputs from previous runs)
#   - workspace/memory/ (agent memory files)
#   - workspace/*.md (agent-generated documents)
#   - sessions, logs, identity, devices (OpenClaw internal state)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
set -euo pipefail

OPENCLAW_STATE_DIR="${OPENCLAW_STATE_DIR:-/home/node/.openclaw}"
SEED_DIR="/opt/openclaw-seed"
CONFIG_FILE="${OPENCLAW_STATE_DIR}/openclaw.json"
WORKSPACE="${OPENCLAW_STATE_DIR}/workspace"

echo "[entrypoint] Starting OpenClaw Gateway initialization..."

# ── Step 0: Fix volume ownership (runs as root) ──────────────────────────────
chown -R node:node "${OPENCLAW_STATE_DIR}"
echo "[entrypoint] Fixed volume permissions for node user."

# ── Step 1: Ensure directory structure ────────────────────────────────────────
mkdir -p "${WORKSPACE}/skills"
mkdir -p "${WORKSPACE}/reports"
# Ensure reports dir is writable by node user (for PDF/Word generation at runtime)
chown -R node:node "${WORKSPACE}/reports"

# ── Step 2: Sync from staging area into volume ────────────────────────────────
# Config — always overwrite with image version
cp "${SEED_DIR}/openclaw.json" "${CONFIG_FILE}"
echo "[entrypoint] Synced openclaw.json from image."

# Identity files — always overwrite
cp "${SEED_DIR}/SOUL.md" "${OPENCLAW_STATE_DIR}/SOUL.md"
cp "${SEED_DIR}/AGENTS.md" "${OPENCLAW_STATE_DIR}/AGENTS.md"
# Also place in workspace so agent can read them
cp "${SEED_DIR}/SOUL.md" "${WORKSPACE}/SOUL.md"
cp "${SEED_DIR}/AGENTS.md" "${WORKSPACE}/AGENTS.md"
echo "[entrypoint] Synced SOUL.md and AGENTS.md."

# Skills — rsync with --delete so removed scripts are cleaned up
rsync -a --delete "${SEED_DIR}/workspace/skills/" "${WORKSPACE}/skills/"
echo "[entrypoint] Synced skills into workspace."

# Python venv — rsync (only updates changed files, fast on repeat boots)
rsync -a --delete "${SEED_DIR}/workspace/.venv/" "${WORKSPACE}/.venv/"
echo "[entrypoint] Synced Python venv into workspace."

# Clean up old layout remnants (from previous image versions)
rm -rf "${OPENCLAW_STATE_DIR}/product_offering_venv" 2>/dev/null || true
rm -rf "${OPENCLAW_STATE_DIR}/skills" 2>/dev/null || true
echo "[entrypoint] Cleaned old layout remnants."

# Fix ownership after sync
chown -R node:node "${OPENCLAW_STATE_DIR}"

# ── Step 3: Write exec-approvals policy (YOLO for Docker) ────────────────────
APPROVALS_FILE="${OPENCLAW_STATE_DIR}/exec-approvals.json"
cat > "${APPROVALS_FILE}" <<'APPROVALS'
{
  "version": 1,
  "defaults": {
    "security": "full",
    "ask": "off",
    "askFallback": "full"
  }
}
APPROVALS
chown node:node "${APPROVALS_FILE}"
echo "[entrypoint] Exec approvals set to auto-approve (Docker YOLO mode)."

# ── Step 5: Exec into OpenClaw ────────────────────────────────────────────────
echo "[entrypoint] Launching OpenClaw Gateway on port 18789..."
exec gosu node node dist/index.js gateway run --allow-unconfigured
