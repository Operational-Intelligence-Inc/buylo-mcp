#!/usr/bin/env sh
set -eu

python -m savings.cli migrate

exec python -m savings.cli serve
