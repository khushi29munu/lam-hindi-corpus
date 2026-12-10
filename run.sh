#!/bin/bash
set -e

source venv/bin/activate

python -m src.pipeline \
  --input data/processed \
  --output output \
  --config config/config.json
