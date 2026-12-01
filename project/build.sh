#!/usr/bin/env bash
# Build Scarab with the memtrace frontend (Intel PIN is not required).
set -euo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
JOBS="${1:-4}"

cd "$REPO_DIR"
git submodule update --init --recursive
make -C src gitrev

export SCARAB_ENABLE_PT_MEMTRACE=1
# DynamoRIO requires GNU 'as' rather than the default C compiler driver.
cmake -S src -B src/build/opt -DCMAKE_BUILD_TYPE=SCARABOPT \
    -DCMAKE_ASM_COMPILER="$(command -v as)"
cmake --build src/build/opt --target scarab --parallel "$JOBS"
