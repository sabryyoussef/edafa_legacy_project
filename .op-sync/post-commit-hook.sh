#!/bin/bash
set -euo pipefail
cd /opt/localaddons/edafa_legacy_project
exec python3 .op-sync/queue-commit.py
