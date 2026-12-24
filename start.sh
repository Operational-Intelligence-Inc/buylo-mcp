#!/usr/bin/env sh
set -eu

python -m savings.cli migrate
python -m savings.cli import-snapshot \
  --path fixtures/snapshot \
  --revision fixture-v1 \
  --mode fixture \
  --activate

exec python -m savings.cli serve
